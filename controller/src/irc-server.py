#!/usr/bin/python3
# -*- coding: utf-8 -*-

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from adrsirlib import Adrsir
import itertools
import threading
import json
import logging
import logging.config
import os
import signal
import time

class InfraredController():
  def __init__(self, logger):
    self.__logger = logger
    self.__ir = Adrsir()
    self.__logger.info(f'Start {self.__class__.__name__}')

  def logging_error(self, err_msg):
    self.__logger.warning(err_msg)

  def finalize(self):
    self.__logger.info(f'Stop  {self.__class__.__name__}')

  def execute(self, event : dict):
    payload = event["payload"]
    repeat_count = int(event["repeat_count"])
    interval_sec = float(event["interval_ms"]) / 1000.0
    command = payload["command"]
    # Create send data
    ir_hex_vals = itertools.repeat(command, repeat_count)
    # send ir-command
    for packet in ir_hex_vals:
      self.__ir.send(packet)
      time.sleep(interval_sec)
    # Create output message
    msg = f'[{event["actor"]}] {payload["message"]}'
    response = {'status_code': 200, 'message': msg}

    return response

class CallbackServer(BaseHTTPRequestHandler):
  def __init__(self, callback, logging_error, *args, **kwargs):
    self.__callback = callback
    self.__logger = logging_error
    super().__init__(*args, **kwargs)

  def do_POST(self):
    raw_length = self.headers.get("Content-Length")

    if raw_length is None:
      err_msg = "Missing Content-Length"
      self.__logger(err_msg)
      self._send_json(400, {"status_code": 400, "message": err_msg})
      return

    try:
      content_length = int(raw_length)
    except ValueError:
      err_msg = "Invalid Content-Length"
      self.__logger(err_msg)
      self._send_json(400, {"status_code": 400, "message": err_msg})
      return

    if content_length <= 0:
      err_msg = "Negative Content-Length"
      self.__logger(err_msg)
      self._send_json(400, {"status_code": 400, "message": err_msg})
      return

    raw_body = self.rfile.read(content_length).decode("utf-8")

    if not raw_body:
      err_msg = "Empty request body"
      self.__logger(err_msg)
      self._send_json(400, {"status_code": 400, "message": err_msg})
      return

    try:
      payload = json.loads(raw_body)
    except json.JSONDecodeError as exc:
      err_msg = f"Invalid JSON: {exc}"
      self.__logger(err_msg)
      self._send_json(400, {"status_code": 400, "message": err_msg})
      return

    try:
      response = self.__callback(payload)
    except Exception as exc:
      err_msg = str(exc)
      self.__logger(err_msg)
      self._send_json(500, {"status_code": 500, "message": err_msg})
      return

    if not isinstance(response, dict):
      response = {"status_code": 200, "message": response}
    status_code = int(response.get("status_code", 200))
    response.setdefault("status_code", status_code)
    self._send_json(status_code, response)

  def _send_json(self, status_code: int, body: dict):
    encoded = json.dumps(body, ensure_ascii=False).encode("utf-8")
    self.send_response(status_code)
    self.send_header("Content-Type", "application/json; charset=utf-8")
    self.send_header("Content-Length", str(len(encoded)))
    self.end_headers()
    self.wfile.write(encoded)

class HttpServer(threading.Thread):
  def __init__(self, port, callback, logging_error):
    super().__init__()
    self.__port = port
    self.__callback = callback
    self.__logging_error = logging_error

  def run(self):
    def handler(*args):
      CallbackServer(self.__callback, self.__logging_error, *args)
    self.server = ThreadingHTTPServer(('', self.__port), handler)
    self.server.serve_forever()

  def stop(self):
    self.server.shutdown()
    self.server.server_close()

class ProcessStatus():
  def __init__(self):
    self.__status = True

  def turn_off(self, signum, frame):
    self.__status = False

  def __call__(self):
    return self.__status

# ================
# = main routine =
# ================
if __name__ == '__main__':
  http_port = 8010
  log_configure = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
      'infoFormat': {
        'format': '[%(asctime)s %(levelname)s] %(name)s %(message)s',
        'datefmt': '%Y/%m/%d %H:%M:%S'
      }
    },
    'handlers': {
      'timeRotate': {
        'class': 'logging.handlers.TimedRotatingFileHandler',
        'formatter': 'infoFormat',
        'filename': '/var/log/irc.log',
        'when': 'W2',
        'backupCount': 5
      },
      'consoleHandler': {
        'class': 'logging.StreamHandler',
        'formatter': 'infoFormat'
      }
    },
    'loggers': {
      'irc': {
        'level': 'INFO',
        'handlers': ['timeRotate', 'consoleHandler']
      }
    }
  }
  # Create infrared controller instance
  logging.config.dictConfig(log_configure)
  ic = InfraredController(logging.getLogger('irc'))
  # Create instance of process status
  proc_stat = ProcessStatus()
  signal.signal(signal.SIGINT, proc_stat.turn_off)
  signal.signal(signal.SIGTERM, proc_stat.turn_off)

  try:
    # Create HTTP server instance
    server = HttpServer(http_port, ic.execute, ic.logging_error)

    # =============
    # = main loop =
    # =============
    server.start()
    while proc_stat():
      time.sleep(0.1)
    server.stop()
  except Exception as ex:
    ic.logging_error(f'Error(main): {ex}')
  # finalize
  ic.finalize()
