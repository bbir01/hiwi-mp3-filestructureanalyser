Usage:
python3 ./mp3header.py -i <inputFile> -o <outputFile> 

The Input has to be the MP3 file to be analysed

The Output will be a JSON file with the description of the structure of the analysed file

If the data of mp3 frames is also required the following script can be used similar to the one above but will include audio data bitstring and hexstring for each mp3 frame.

Usage:
python3 ./mp3data.py -i <inputFile> -o <outputFile> 

The Output will also be a JSON file, just with additional information regarding audio data content. Note that empty bytes are encoded with -.
