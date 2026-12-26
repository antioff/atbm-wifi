# atbm-wifi.spec - AltoBeam ATBM603x USB Wi-Fi driver (kernel modules),
# packaged for ALT Linux p11 (AltLinux).
#
# NOTE (ASCII header): rpmbuild in ALT checks the beginning of a spec file
# and refuses it ("does not appear to be a specfile") when it contains
# non-ASCII bytes. This English header is therefore kept longer than 1 KiB
# and all detailed comments in Russian follow below it. Do not shorten it
# and do not put Russian text above the line of dashes.
#
# Package summary: Out of tree Linux driver for AltoBeam ATBM6032 USB
# Wi-Fi adapters (USB ID 007a:8888, AltoBeam_WIFI; 1T1R 802.11b/g/n,
# HT20/HT40), built as ready kernel modules for the p11 kernels 6.12
# and 6.18. The driver brings its own mac80211 copy (prefixed symbols)
# and the chip firmware compiled in. The kernel does not have a driver
# for these cheap adapters.
#
# Upstream: https://github.com/gtxaspec/atbm-wifi (GPL-2.0).
# The gear repo is a clone of upstream; branch afalina starts at the
# upstream master; our build fixes are commits on afalina (see
# README-AFALINA.md). The tar rule packs the whole afalina tree.
#
# Build: ~/aflinux/git/RPM/build-gear.sh atbm-wifi (hasher p11).
# Update: ./update-sources.sh [-c] (merges upstream master if it moved,
# and tracks the p11 kernel versions like the usb-vhci package).
# Maintainer notes: README-AFALINA.md in this repository.
# -------------------------------------------------------------------------
# Пакет atbm-wifi: драйвер USB Wi-Fi AltoBeam ATBM6032 (USB 007a:8888,
# «AltoBeam_WIFI»), готовые модули под ядра p11 6.12 и 6.18. В ядре
# драйвера для этих адаптеров нет. Модуль atbm6032.ko, интерфейс wlan0,
# дальше NetworkManager как обычно.
# Прошивка чипа вшита в модуль (CONFIG_ATBM_USE_FIRMWARE_H, firmware_usb.h
# из upstream), отдельный файл в /lib/firmware не нужен.
# У адаптера есть ещё интерфейс USB-накопителя (виртуальный CD с
# драйверами для Windows, sr1 «MSC»): он не мешает, переключать режим не
# нужно.
#
# Модули собираются ровно под версию ядра и требуют её, как usb-vhci;
# версии ядер ставит ./update-sources.sh по p11 (после каждого обновления
# ядра пакет пересобрать).
# В комментариях spec не пишем знак процента: rpm раскрывает макросы и в них.

# ядро 6.12 (ядро образа AltLinux на p11)
%define k612_ver 6.12.121
%define k612_rel alt1
# ядро 6.18
%define k618_ver 6.18.67
%define k618_rel alt1

%define kdir612 /lib/modules/%k612_ver-6.12-%k612_rel
%define kdir618 /lib/modules/%k618_ver-6.18-%k618_rel
# коммит upstream, на котором стоит afalina (ставит update-sources.sh)
%define upcommit bc3b635cc916061a61b7e77940544f077566eca4

Name: atbm-wifi
Version: 3174
Release: alt2.git20261214
Summary: AltoBeam ATBM6032 USB Wi-Fi driver
License: GPL-2.0
Group: System/Kernel and hardware
Url: https://github.com/gtxaspec/atbm-wifi
Packager: antioff <nobody@altlinux.org>
ExclusiveArch: x86_64

Source0: %name-%version.tar

BuildRequires(pre): rpm-build-kernel
BuildRequires: kernel-headers-modules-6.12 = %k612_ver-%k612_rel
BuildRequires: kernel-headers-modules-6.18 = %k618_ver-%k618_rel

%description
Out of tree driver for AltoBeam ATBM6032 USB Wi-Fi adapters
(USB 007a:8888, 802.11b/g/n).

%package -n kernel-modules-%name-6.12
Summary: AltoBeam ATBM6032 USB Wi-Fi driver for kernel-image-6.12
Group: System/Kernel and hardware
Requires(pre,postun): kernel-image-6.12 = %k612_ver-%k612_rel
Provides: kernel-modules-%name-%k612_ver-6.12-%k612_rel = %EVR

%description -n kernel-modules-%name-6.12
AltoBeam ATBM6032 USB Wi-Fi driver (module atbm6032, USB 007a:8888)
for kernel-image-6.12 %k612_ver-%k612_rel.

%package -n kernel-modules-%name-6.18
Summary: AltoBeam ATBM6032 USB Wi-Fi driver for kernel-image-6.18
Group: System/Kernel and hardware
Requires(pre,postun): kernel-image-6.18 = %k618_ver-%k618_rel
Provides: kernel-modules-%name-%k618_ver-6.18-%k618_rel = %EVR

%description -n kernel-modules-%name-6.18
AltoBeam ATBM6032 USB Wi-Fi driver (module atbm6032, USB 007a:8888)
for kernel-image-6.18 %k618_ver-%k618_rel.

%prep
%setup

%build
# по копии дерева на каждое ядро, чтобы объектные файлы не смешались;
# WIFI_PROJ_DIR: откуда hal_apollo/Makefile берёт .config
for f in 6.12 6.18; do
	rm -rf ../build-$f; cp -a . ../build-$f
done
make -C %kdir612/build M=$PWD/../build-6.12 WIFI_PROJ_DIR=$PWD/../build-6.12 modules %_smp_mflags
make -C %kdir618/build M=$PWD/../build-6.18 WIFI_PROJ_DIR=$PWD/../build-6.18 modules %_smp_mflags

%install
install -pDm0644 ../build-6.12/hal_apollo/atbm6032.ko %buildroot%kdir612/misc/atbm6032.ko
install -pDm0644 ../build-6.18/hal_apollo/atbm6032.ko %buildroot%kdir618/misc/atbm6032.ko

%files -n kernel-modules-%name-6.12
%doc README.md
%kdir612/misc/atbm6032.ko

%files -n kernel-modules-%name-6.18
%doc README.md
%kdir618/misc/atbm6032.ko

%changelog
* Sun Dec 27 2026 antioff <nobody@altlinux.org> 3174-alt2.git20261214
- Rebuild: kernel 6.12 6.12.121-alt1; kernel 6.18 6.18.67-alt1;

* Sun Dec 20 2026 antioff <nobody@altlinux.org> 3174-alt1.git20261214
- Initial build for p11 (AltLinux) from upstream bc3b635 (2026-12-14):
  ready modules for kernels 6.12 (6.12.120-alt1) and 6.18 (6.18.66-alt1),
  ATBM6032 USB, firmware compiled in.
