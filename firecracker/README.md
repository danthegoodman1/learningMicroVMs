# Firecracker demos

- `spawn.sh` boots a VM with TAP networking, NAT, and SSH.
- [`with_metadata/`](with_metadata/) adds an instance metadata service at
  `169.254.169.254`, for one or several VMs.
- [`with_mounting/`](with_mounting/) boots a read-only rootfs with a writable
  overlay.
- [`with_snapshot/`](with_snapshot/) benchmarks snapshot and restore.

[`../fast-start/`](../fast-start/) has the fastest boot and restore
configurations. [`../memory-hotplug/`](../memory-hotplug/) and
[`../overcommit-demo/`](../overcommit-demo/) also cover Firecracker.

## Setup

```bash
./dl_reqs.sh
```

This downloads Firecracker, a Linux 5.10 guest kernel, the Ubuntu 22.04 rootfs,
and its SSH key.

## Base VM

Start the Firecracker process, which listens on `/tmp/firecracker.socket`:

```bash
./server.sh
```

In another terminal, configure and boot the VM, then connect:

```bash
./spawn.sh
ssh -i ./ubuntu-22.04.id_rsa root@172.16.0.2
```

## Further reading

- [Firecracker API spec](https://github.com/firecracker-microvm/firecracker/blob/main/src/firecracker/swagger/firecracker.yaml)
- [Firecracker's own boot-time test](https://github.com/firecracker-microvm/firecracker/blob/main/tests/integration_tests/performance/test_boottime.py)
- [Julia Evans: start a VM in less than a second](https://jvns.ca/blog/2021/01/23/firecracker--start-a-vm-in-less-than-a-second/)
  and the [Docker bridge script](https://gist.github.com/jvns/e13e6f498d26b584d8ab66651cdb04e0)
  these demos started from
- [firecracker-init-lab](https://github.com/alexellis/firecracker-init-lab), an example init written in Go
- Hacker News on Firecracker [memory usage](https://news.ycombinator.com/item?id=36666782),
  especially [this comment](https://news.ycombinator.com/item?id=36669740)
