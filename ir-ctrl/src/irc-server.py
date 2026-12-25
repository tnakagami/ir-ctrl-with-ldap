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
  def __init__(self, log_configure):
    logging.config.dictConfig(log_configure)
    self.__logger = logging.getLogger(config_name)
    self.__ir = Adrsir()
    self.__logger.info('Start {}'.format(self.__class__.__name__))

  def logging_error(self, err_msg):
    self.__logger.warning(err_msg)

  def finalize(self):
    self.__logger.info('Stop {}'.format(self.__class__.__name__))

  def execute(self, event):
    raise NotImplemented

class CallbackServer(BaseHTTPRequestHandler):
  def __init__(self, callback, *args):
    self.__callback = callback
    super().__init__(*args)

  def do_POST(self):
    try:
      content_length = int(self.headers.get('content-length'))
      request = self.rfile.read(content_length).decode('utf-8')
      response = self.__callback(request)
    except Exception as ex:
      response = {'status_code': 500, 'message': str(ex)}

    self.send_response(response['status_code'])
    self.send_header('Content-type', 'application/json; charset=utf-8')
    self.end_headers()
    self.wfile.write(json.dumps(response).encode('utf-8'))

class HttpServer(threading.Thread):
  def __init__(self, port, callback):
    super().__init__()
    self.__port = port
    self.__callback = callback

  def run(self):
    def handler(*args):
      CallbackServer(self.__callback, *args)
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

  def __call__():
    return self.__status

# ================
# = main routine =
# ================
if __name__ == '__main__':
  http_port = os.getenv('IRC_SERVER_PORT', '8010')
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

  # Create instance of process status
  proc_stat = ProcessStatus()
  signal.signal(signal.SIGINT, proc_stat.turn_off)
  signal.signal(signal.SIGTERM, proc_stat.turn_off)
  # Create infrared controller instance
  ic = InfraredController(log_configure)

  try:
    # Create HTTP server instance
    server = HttpServer(int(http_port), ic.execute)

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
