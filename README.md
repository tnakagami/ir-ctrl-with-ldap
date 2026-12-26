# Infrared Controller server with LDAP
This app controls infrared-devices by using `ADRSIR`.

## References
`ADRSIR`  is an infrared learning remote control board for Raspberry Pi.

For more details about `ADRSIR`, please refer to [this link](https://bit-trade-one.co.jp/product/module/adrsir/).

## Prerequisite
I assume that host environment is satisfied with the following conditions.

| Name | Detail | Command |
| :--- | :--- | :--- |
| Device | Raspberry Pi 3 Model B Plus Rev 1.3 | `cat /proc/cpuinfo \| sed -e "s/\s\s*/ /g" \| grep -oPi "(?<=model)(.*)" \| tr -d ':'` |
| Architecture | aarch64 (64-bit) | `uname -m` |
| OS | Debian GNU/Linux 13 (trixie) | `cat /etc/os-release \| grep -oP '(?<=PRETTY_NAME=")(.*)(?=")'` |

But because of using docker environment, you can use the other architecture such as amd64, arm64v8, i386 etc.

Before running this app, you should modify `/boot/firmware/config.txt` as follow:

```bash
# ------
# Before
# ------
# Uncomment some or all of these to enable the optional hardware interfaces
#dtparam=i2c_arm=on

# ------
# After
# ------
# Uncomment some or all of these to enable the optional hardware interfaces
dtparam=i2c_arm=on  #  <--- Enabled
```

Then, you need to reboot. Therefore, you run the following command.

```bash
sudo reboot
```

## Preparations
1. Install `git` and `docker` to your pc and enable each service.
2. Run the following command and change current directory to this project.

    ```bash
    git clone https://github.com/tnakagami/ir-ctrl-with-ldap.git
    ```

3. Create `.env` files by following markdown files.

    | Target | Path | Detail |
    | :----- | :----- | :----- |
    | database | `./env_files/database/.env` | [README.md](./env_files/database/README.md) |
    | web      | `./env_files/web/.env`      | [README.md](./env_files/web/README.md) |

3. Create `.env` file in the top directory of current project. The `.env` file consists of three environment variables.

    | Environment variable | Example          | Enables (option) |
    | :-----               | :-----           | :----- |
    | `IRC_ACCESS_LINK`    | 192.168.0.7:4321 | Valid IP address and valid port number |
    | `IRC_TZ`             | UTC              | `UTC, Asia/Tokyo, etc.` |
    | `IRC_SERVER_PORT`    | 8000             | From 1024 to 65535 |

    Please see [env.sample](./env.sample) for details.

## Execution
1. Run the following command.

    ```bash
    ./wrapper.sh build
    ```

2. Conduct database migration. Please see [README.md](./web/README.md) for details.

3. Type the following command and create docker containers.

    ```bash
    ./wrapper.sh start
    ```

4. Access to `web` container from your web browser.