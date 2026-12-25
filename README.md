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