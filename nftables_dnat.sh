# for testing

echo "table ip nat {
        chain prerouting {
                type nat hook prerouting priority -100; policy accept;
        }

        chain output {
                type nat hook output priority -100; policy accept;
                ip saddr 127.0.0.1 udp dport 53 dnat to 127.0.0.1:1053
        }

        chain postrouting {
                type nat hook postrouting priority 100; policy accept;
        }
}" \
| sudo nft -f - # merge current ruleset with piped content