# Bubblewrap sandboxes

Start with `internet-and-metadata-only-nft.sh`. Its sandbox can reach the
internet and one metadata port on the host; nftables rules block the rest of the
host and all private networks.

`install.sh` installs the packages these scripts need.

| Script | Shows |
| --- | --- |
| `internet-and-metadata-only-nft.sh` | Internet and metadata access only, with nftables |
| `internet-and-metadata-only.sh` | The same policy with iptables |
| `prepared-interface-limit-resources.sh` | A veth network plus CPU and memory limits from `systemd-run` |
| `prepared-interface.sh` | A veth network with internet access and no firewall |
| `limit-resources.sh` | CPU and memory limits alone |
| `with-internet-no-localhost.sh` | Rootless internet access through `slirp4netns` (commands to type) |
| `interface-listener.sh` | Building the veth network by hand (commands to type) |

A sandbox and the host can also talk over a shared Unix socket if both can
access its path; test it with `nc`.
