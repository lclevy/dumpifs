# dumpifs.py, a tool to extract files and metadata from QNX IFS images

V0.91, 11sep2024

Laurent Clevy 

## Introduction and motivation

Despite official QNX tool (https://www.qnx.com/developers/docs/6.5.0SP1.update/com.qnx.doc.neutrino_utilities/d/dumpifs.html), there is no tool which allows automation to deal with IFS images:
- How to extract all ELF files for example ?
- How to export files in a packaged way, like a zip archives

Inspired by the useful but "dirty hack dumpifs" at https://github.com/askac/dumpifs/tree/master, I wrote a python version as a cli tool and library for automation : dumpifs.py

## Features

- parse startup header
- uncompress image (lzo only today, easy to add zlib for example)
- parse image
- extract image to disk
- **extract metadata as python dictionary, which can be exported to a json file**
- **extract all files as zip archive (with md5 and first bytes)**
- compute md5 for all files
- show first bytes of all files, for triage
- *usage as a library for scripting*

## Requirements

- https://pypi.org/project/python-lzo/

Tested with Python 3.11 and Windows 10/Ubuntu 22.04

## Usage
```
>python dumpifs.py -h
usage: dumpifs.py [-h] [-v VERBOSE] [-u UNCOMPRESSED] [-j JSON] [-m] [-i] [-f FILE] [-q] [-a ARCHIVE] imagefile

positional arguments:
  imagefile        image file

options:
  -h, --help       show this help message and exit
  -v VERBOSE       verbose level
  -u UNCOMPRESSED  output uncompressed image in -file-
  -j JSON          output metadata as json file
  -m               compute md5
  -i               extract first 16 bytes of files for identification
  -f FILE          extract file
  -q               no default output
  -a ARCHIVE       extract files in zip archive
```

```
>python dumpifs.py -v 1  ifs-primary.bin
  Offset     Size    Entry Name
    2000      100     ---- Startup-header flags1=9 flags2=0 paddr_bias=0
                           ['lzo', 'virtual', 'little-endian']
                           preboot_size=0x0
                           image_paddr=0x83000000, stored_size=0x1071e98
                           startup_size=0x51108, imagefs_size=0x293a22c
                           ram_paddr=0x83000000, ram_size=0x298b334
                           startup_vaddr=0x83000800
                           addr_off=0x0
    2100    51108 83000800 startup.*
       0       5c     ---- Image-header mountpoint=b'/'
                           flags=0x4, script=3 boot=3758096386 mntflg=0
      5c     45dc     ---- Image-directory
      74              ---- b''
    ----       24     ---- b'usr/lib/libsecuritymanager.so.0' -> b'usr/lib/libsecuritymanager.so.0.1.0'
    ----       24     ---- b'usr/lib/libsecuritymanager.so' -> b'usr/lib/libsecuritymanager.so.0.1.0'
    ----       1f     ---- b'usr/lib/libbspal_trng.so.0' -> b'usr/lib/libbspal_trng.so.0.1.0'
    ----       1f     ---- b'usr/lib/libbspal_trng.so' -> b'usr/lib/libbspal_trng.so.0.1.0'
...
    4ef8    cd000     ---- b'proc/boot/procnto-smp-instr'
   d1ef8     c878     ---- b'bin/login'
   de770      6ad     ---- b'etc/qtd.conf'
   deef8    a1e79     ---- b'proc/boot/libc.so.4'
  180d71      145     ---- b'etc/system_state/system_state.ini'
  180ef8     2283     ---- b'usr/lib/libstringsa64.so.1'
...
 2935ad4     2c7e     ---- b'etc/slm.xml'
 2938752     1ad6     ---- b'usr/lib/graphics/iMX8QXP/graphics.conf'
Checksums: image=0x7c588017 startup=0x9a384b09
```

The following command extract files in a zip archive (-a primary.zip) and metadata in json format (-j primary.json):
```
>python dumpifs.py -v 1 -a primary.zip -i -m -j primary.json -u primary_image.bin ifs-primary-rsa1025ph2_s400_run2-signed.bin
```
* with -u, image is exported to primary_image.bin
* with -m, md5 is also included in json
* with -i, first 16 bytes are included in json too, to recognize ELF or text files, for example. Combined with -a, first bytes are set as zip comment for each file, so you can select with file to extract based on them.


## json format

### file

Type is 0x8000 (32768). It is stored at offset 20081 in image. Based on Hex value and extension, it is likely a configuration file in text/ini format.

```
           {
                "mode": "664",
                "gid": 1000,
                "uid": 1000,
                "ino": 244,
                "name": "etc/display_mgr/display_mgr.ini",
                "type": 32768,
                "offset": 20081,
                "size": 109,
                "hex": "5b446973706c61795374617465436f6e",
                "md5": "6f1db3b43402325bae8b2810e061c2c2"
            },
```
This is an ELF file based on hex value. This is the QNX neutrino kernel.
```
            {
                "mode": "755",
                "gid": 1000,
                "uid": 1000,
                "ino": 3758096386,
                "name": "proc/boot/procnto-smp-instr",
                "type": 32768,
                "offset": 20216,
                "size": 839680,
                "hex": "7f454c46020101000000000000000000",
                "md5": "a3b018f9023e176437fe6ee682be8e7a"
            },
```

### link
```
            {
                "mode": "1777",
                "gid": 0,
                "uid": 0,
                "ino": 10,
                "name": "usr/bin/pdebug",
                "type": 40960,
                "dst": "proc/boot/pdebug"
            },
```

### zip archive

All files has been extracted to a zip archive.
```
>"c:\Program Files\7-Zip\7z.exe" l primary.zip

7-Zip 23.01 (x64) : Copyright (c) 1999-2023 Igor Pavlov : 2023-06-20

Scanning the drive for archives:
1 file, 15208215 bytes (15 MiB)

Listing archive: primary.zip

--
Path = primary.zip
Type = zip
Physical Size = 15208215

   Date      Time    Attr         Size   Compressed  Name
------------------- ----- ------------ ------------  ------------------------
...
1980-01-01 00:00:00 .....          109           88  etc\display_mgr\display_mgr.ini
1980-01-01 00:00:00 .....       839680       408048  proc\boot\procnto-smp-instr
1980-01-01 00:00:00 .....        51320        20568  bin\login
1980-01-01 00:00:00 .....         1709          312  etc\qtd.conf
1980-01-01 00:00:00 .....       663161       307680  proc\boot\libc.so.4
1980-01-01 00:00:00 .....          325          216  etc\system_state\system_state.ini
1980-01-01 00:00:00 .....         8835         1259  usr\lib\libstringsa64.so.1
...
```

first byte are included as comment in zip, here "<!DOCTYPE SLM_sy", for XML
```
Path = etc\slm.xml
Folder = -
Size = 11390
Packed Size = 1821
Modified = 1980-01-01 00:00:00
Created =
Accessed =
Attributes =  01800000
Encrypted = -
Comment = <!DOCTYPE SLM_sy
CRC = 99473371
Method = Deflate
Characteristics =
Host OS = FAT
Version = 20
Volume Index = 0
Offset = 15186575
```