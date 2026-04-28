#!/bin/bash

rm -f io/embed_test/*.json*

msg="abcdefghijklmnopqrstuvwxyz0123456789"

for f in io/embed_test/*.mp3; do
    ./mp3fsa -i "$f" -o "$f.json" -d
    ./mp3fsa -i "$f.json" -o "$f.json-stego.mp3" -r -e "$msg"
done
