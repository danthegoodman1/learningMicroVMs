# learningMicroVMs

Runnable demos of microVMs, sandboxes, and process checkpointing.

## Start here

| To learn about | Go to |
| --- | --- |
| Booting and restoring VMs in milliseconds | [`fast-start/`](fast-start/), with results in [`REPORT.md`](fast-start/REPORT.md) |
| Running an OCI image in a microVM | [`fast-start/supervisor/`](fast-start/supervisor/) |
| Growing a running VM's memory | [`memory-hotplug/`](memory-hotplug/) |
| Overcommitting host memory with swap | [`overcommit-demo/`](overcommit-demo/) |
| Sandboxing a process without a VM | [`bubblewrap/`](bubblewrap/) |

## Demos by VMM

| Demo | [Firecracker](firecracker/) | [Cloud Hypervisor](cloud-hypervisor/) | [QEMU](qemu/) |
| --- | --- | --- | --- |
| Basic boot with networking | [`spawn.sh`](firecracker/spawn.sh) | [`spawn.sh`](cloud-hypervisor/spawn.sh) | [`spawn.sh`](qemu/spawn.sh) |
| Metadata service | [`with_metadata`](firecracker/with_metadata/) | [`with_metadata`](cloud-hypervisor/with_metadata/) | [`with_metadata`](qemu/with_metadata/) |
| Read-only rootfs with overlay | [`with_mounting`](firecracker/with_mounting/) | [`with_mounting`](cloud-hypervisor/with_mounting/) | [`with_mounting`](qemu/with_mounting/) |
| Snapshot and restore | [`with_snapshot`](firecracker/with_snapshot/) | [`with_snapshot`](cloud-hypervisor/with_snapshot/) | [`with_snapshot`](qemu/with_snapshot/) |
| Shared host directory | | [`with_virtiofs`](cloud-hypervisor/with_virtiofs/) | [`with_virtiofs`](qemu/with_virtiofs/) |
| Custom Rust virtio-fs daemon, hotplugged and snapshotted | | [`with_custom_virtiofs`](cloud-hypervisor/with_custom_virtiofs/) | [`with_custom_virtiofs`](qemu/with_custom_virtiofs/) |
| Fast start | [`fast-start`](fast-start/) | [`fast-start`](fast-start/) | |
| Memory hotplug | [`memory-hotplug`](memory-hotplug/) | [`memory-hotplug`](memory-hotplug/) | [`memory-hotplug`](memory-hotplug/) |
| Memory overcommit | [`overcommit-demo`](overcommit-demo/) | [`overcommit-demo`](overcommit-demo/) | [`overcommit-demo`](overcommit-demo/) |

`snapshot-compare.sh` runs the `with_snapshot` benchmark on all three VMMs.

## Containers and checkpointing

- [`runsc/`](runsc/): run OCI bundles under gVisor.
- [`checkpointing-runsc/`](checkpointing-runsc/): checkpoint and restore a gVisor container.
- [`checkpoint-podman/`](checkpoint-podman/): checkpoint and restore a networked container with Podman and CRIU.
- [`deno-criu/`](deno-criu/): checkpoint and restore a bare Deno process with CRIU.

## Building disk images

`fast-start/supervisor/oci_to_disk.sh` turns an OCI image into an ext4 or EROFS
disk:

```bash
fast-start/supervisor/oci_to_disk.sh python:3.12-slim python.ext4
```

The `fast-start` supervisor runs these disks as they are. The `spawn.sh` demos
need an image with a working `/sbin/init` and an SSH server. EROFS output also
needs the `fast-start-mkfs` Docker image, which `fast-start/setup.sh` builds.

[`resize2fs`](https://linux.die.net/man/8/resize2fs) shrinks an ext4 image to
its minimum size.

[skopeo](https://github.com/containers/skopeo) and [umoci](https://umo.ci/)
unpack an image without Docker:

```bash
skopeo copy docker://hello-world:latest oci:./img:latest
umoci unpack --image ./img:latest bundle
runc run -b bundle container-name
```

## Linux namespaces

- [What are namespaces and cgroups, and how do they work?](https://blog.nginx.org/blog/what-are-namespaces-cgroups-how-do-they-work)
- [`unshare`](https://man7.org/linux/man-pages/man1/unshare.1.html) creates namespaces on demand and cleans them up on exit.
