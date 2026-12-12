+++
date = '2025-04-13T17:37:50-07:00'
draft = false
title = 'Meshtastic Bring Up'
+++

Flashing the LoRa Heltec V3 device turned out to be quite easy using the [web flasher](https://flasher.meshtastic.org/). I just needed to follow the instructions on the site.

A couple of things tripped me up:

- Web flashing is only possible with a browser that supports web serial. Chrome, Edge, and Opera browers support it but Firefox does not.
- My operating system of choice is Linux. Make sure your user is in the `dialout` group. Run `sudo usermod -a -G dialout <username>` in a terminal.

I used Chrome. It was smooth sailing after that.

From here on out, I just need to use the Meshtastic CLI. Note: Most of the videos on YouTube use the Meshtastic app, but I didn't want to use bluetooth (just didn't want to add another bluetooth device to my list of other bluetooth devices my bluetooth enabled devices can pick up).

The Meshtastic CLI is written in python, which I am comfortable with. I followed my usual procedure of installing it in a virtual environment.

After creating a virtual environment (`python3.12 -m venv meshtastic`), I installed the meshtastic cli:
```
cd meshtastic
source bin/activate
pip install --upgrade pytap2
pip install --upgrade meshtastic
```

I then set the region to US:
```
meshtastic --set lora.region us
```

In order to identify the nodes, I set names for them:

```
meshtastic --set-owner 'client node salt' --set-owner-short 'SALT'
meshtastic --set-owner 'client node chilli' --set-owner-short 'CHIL'
```

Apparently, the short name is only 4 letters long.

I also want to restrict the nodes' roles as "client" nodes.
```
meshtastic --set device.role CLIENT_MUTE
```
