+++
date = '2025-07-04T16:34:42-07:00'
draft = false
title = 'Meshtastic Comms'
+++

It took me a while to get this going. I followed [this blog](https://adrelien.com/how-to-add-keyboard-to-your-meshtastic-node/).

First of all, getting the M5Stack Cardkb from Aliexpress took a couple of months. I'm not sure whether it was an Aliexpress issue or a tariff issue, but I did manage to get two of them.

I think I had fumbled the setup the first time for the two devices, so I reflashed the devices again. I again used the webflasher. It's really easy to use. I flashed both nodes first.

The devices tend to reboot when a configuration is set, so I tried setting all the configurations for the newly flashed device.

```
meshtastic --set lora.region US --set-owner 'client node salt' --set-owner-short 'SALT' --set device.role CLIENT_MUTE --set canned_message.enabled true --set canned_message.allow_input_source cardkb
meshtastic --set lora.region US --set-owner 'client node chilli' --set-owner-short 'CHIL' --set device.role CLIENT_MUTE --set canned_message.enabled true --set canned_message.allow_input_source cardkb
```

My crap soldering may be disconnecting the cardkb, but if I'm careful, I'm able to broadcast a message from one node and the other node picks it up, and vice versa. So yay!
