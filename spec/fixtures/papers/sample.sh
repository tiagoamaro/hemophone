#!/bin/sh
# Optional regeneration from the cited CC BY 4.0 originals in README.md.
set -eu
cd "$(dirname "$0")"
sample() {
  magick "$1.png" -crop "$2" +repage -colorspace Gray "$3" -filter Box -resize '48x24!' -flip -depth 8 gray:- |
    od -An -v -tu1 | awk 'BEGIN {
      printf "column"
      for (i=1;i<=24;i++) printf ",%d",i
      print ""
    }
    { for (i=1;i<=NF;i++) value[n++]=$i }
    END {
      if (n!=1152) exit 1
      for (x=0;x<48;x++) {
        printf "%d",x
        for (y=0;y<24;y++) printf ",%d",value[y*48+x]
        print ""
      }
    }' > "$1.csv"
}
sample pone.0146790.g001 475x460+70+935 -negate
sample pcbi.1005995.g001 1060x360+245+842 -normalize
sample pbio.3000658.g001 640x250+1350+615 -normalize
