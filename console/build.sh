#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -B ../channel/check.py
export DEVKITPRO="${DEVKITPRO:-/opt/devkitpro}"
export DEVKITPPC="$DEVKITPRO/devkitPPC"
export PATH="$DEVKITPPC/bin:$DEVKITPRO/tools/bin:$PATH"
src="${BO_SOURCE:-../../bo-base}"
tls="$src/dolphin/Externals/mbedtls"
tmp=$(mktemp -d)
bear="${BEARSSL_SRC:?Set BEARSSL_SRC to a BearSSL source directory}"
bearlib="${BEARSSL_WII:?Set BEARSSL_WII to the Wii libbearssl.a}"
flags=(-I. -I"$bear/inc" '-DMBEDTLS_CONFIG_FILE="check_config.h"' -O2 -Wall -mcpu=750 -meabi -mhard-float -mrvl -DGEKKO -DHW_RVL -ffunction-sections -fdata-sections -I"$DEVKITPRO/libogc/include" -I"$tls/include" -I../game-code/PPOnline/include -DWII_SPARSE_AUDIT=1)
for f in sha256 platform_util ecdsa ecp ecp_curves bignum constant_time md hmac_drbg; do
    powerpc-eabi-gcc "${flags[@]}" -c "$tls/library/$f.c" -o "$tmp/$f.o"
done
powerpc-eabi-gcc "${flags[@]}" -c roots.c -o "$tmp/roots.o"
powerpc-eabi-gcc "${flags[@]}" -std=gnu11 -c gcadapter.c -o "$tmp/gcadapter.o"
powerpc-eabi-g++ -DCHECK_BUILD=${CHECK_BUILD:-11} "${flags[@]}" -Os -std=gnu++17 -fno-exceptions -fno-rtti main.cpp "$tmp/"*.o "$bearlib" -Wl,--gc-sections -L"$DEVKITPRO/libogc/lib/wii" -lwiikeyboard -lfat -lwiiuse -lbte -logc -lm -o "$tmp/test.elf"
mkdir -p build
elf2dol "$tmp/test.elf" build/boot.dol
cp "$tls/LICENSE" build/mbedtls-LICENSE.txt
sha256sum build/boot.dol
