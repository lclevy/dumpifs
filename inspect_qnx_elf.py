#extract name for ELF files from IFS image

from dumpifs import qifs
import sys
from binascii import unhexlify
import json

ELF_SIGN='7f454c46020101000000000000000000'
HEADER_SIZE = 16

#python inspect_qnx_elf.py ifs-primary.bin
if len(sys.argv)==2:
  #using qifs parsing and get_file()
  ifs_image = qifs( sys.argv[1], True ) #ifs image, quiet=True

  #save metadata
  ifs_image.export_metadata( 'metadata.json' )
  #save uncompressed image
  with open( 'image.bin', 'wb') as out_uncomp:
    out_uncomp.write( ifs_image.decomp_image )
    
  for e in ifs_image.ifs['image']['entries']:
    if e['type'] == qifs.DIRENT_TYPE_FILE: 
      file_data = ifs_image.get_file( e )
      if file_data[:qifs.ZIP_COMMENT_SIZE]==unhexlify(ELF_SIGN): #02=64bits,01=little, 01=version, 00=sysv
        print(e['name'])

elif len(sys.argv)==3: #json, decomp_image

  with open(sys.argv[1], 'r') as jsonf: #metadata
    metadata = json.load(jsonf)
    with open(sys.argv[2], 'rb') as imagef: #uncompressed image
      for e in metadata['image']['entries']: #using entries in metadata
        if e['type'] == qifs.DIRENT_TYPE_FILE:
          if 'hex' in e: #has been stored using -i option (python inspect_qnx_elf.py primary.json primary_image.bin)
            if e['hex']==ELF_SIGN:
              print(e['name'])
          else: #no hex : python inspect_qnx_elf.py metadata.json image.bin
            offset = e['offset']
            size = e['size']
            imagef.seek(offset)
            file_data = imagef.read( min(HEADER_SIZE, size) ) #read file content from uncompressed image
            if file_data[:min(HEADER_SIZE, size)]==unhexlify(ELF_SIGN): #02=64bits,01=little, 01=version, 00=sysv
              print(e['name'])
          