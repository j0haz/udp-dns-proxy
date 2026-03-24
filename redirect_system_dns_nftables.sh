#!/bin/bash

# old: iptables
#sudo iptables -t nat -I OUTPUT 1 -s 127.0.0.1 -d 127.0.0.53 -p udp --dport 53 -j DNAT --to 127.0.0.1:1053
#sudo iptables -t nat -S

: '
sudo nft add table ip nat
sudo nft add chain ip nat output { type nat hook output priority 0 \; }
sudo nft insert rule ip nat output position 1 ip saddr 127.0.0.1 ip daddr 127.0.0.53 udp dport 53 dnat to 127.0.0.1:1053
sudo nft list chain ip nat output;
'

sudo nft -f dns_redirect.nft