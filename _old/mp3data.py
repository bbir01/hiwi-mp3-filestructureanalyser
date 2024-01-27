#################### License #########################################
#
# BSD-3-Clause / “New BSD License”
#
# Copyright 2023 Otto-von-Guericke University Magdeburg, Advanced Multimedia and Security Lab (AMSL), Christian Kraetzer, Bernhard Birnbaum, Jost Alemann
# All rights reserved
#
#
# Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:
# 
# 1. Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.
# 
# 2. Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.
#
# 3. Neither the name of the copyright holder nor the names of its contributors may be used to endorse or promote products derived from this software without specific prior written permission.
# 
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS “AS IS” AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.  
#
#
#######################################################################


import sys
import getopt
import json
import pathlib
import math

import mp3utils
from mp3utils import byteToBits

ID3V1_ID = b"\x54\x41\x47" #TAG
ID3V2_ID = b"\x49\x44\x33" #ID3

######################### pending todos #########################
#TODO [#1]: id3v2 - currently only v2.3 is implemented as this is the most common; see https://exiftool.org/TagNames/ID3.html
#TODO [#2]: id3v2 - verify id3v2 header 'flags' information, e.g. extended header etc., see https://mutagen-specs.readthedocs.io/en/latest/id3/id3v2.4.0-structure.html#id3v2-header
#TODO [#3]: id3v2 - parse 2 flag bytes of each id3v2 frame header, see https://mutagen-specs.readthedocs.io/en/latest/id3/id3v2.4.0-structure.html#id3v2-frame-overview
#TODO [#4]: VBR headers - unimplemented headers, see https://www.codeproject.com/Articles/8295/MPEG-Audio-Frame-Header#VBRHeaders
#TODO [#5]: crc - validate crc if included, see http://www.mpgedit.org/mpgedit/mpeg_format/mpeghdr.htm
#TODO [#6]: unchecked fields - validation pending but optional: private, mode/modeExt, copyright, original, emphasis

######################### parsing #########################
def identifyId3v1(audioData, integrityHandler, defaultOffset): #implements id3v1.1
    global ID3V1_ID
    ID3V1_SIZE = 128
    ID3V1_SIZE_PL = 125

    #search for 'TAG' which is the id3v1 identifier
    idPos = audioData.find(ID3V1_ID, defaultOffset)

    #if tag not found, abort
    if idPos == -1:
        integrityHandler.addReport("INFO", "Id3v1", "NotFound", f"File does not contain {ID3V1_ID.decode()}-Tag from position {defaultOffset}.")
        return None

    plPos = idPos + 3

    #check if payload data is available
    if idPos + ID3V1_SIZE > len(audioData):
        plLen = len(audioData) - plPos
        plMissing = ID3V1_SIZE_PL - plLen

        integrityHandler.addReport("ERROR", "Id3v1", "UnexpectedEof", f"Unexpected EOF after {ID3V1_ID.decode()}-Tag, missing {plMissing} bytes.")
        return {
            "idPos": idPos,
            "plPos": plPos,
            "plLen": plLen
        }

    plLen = ID3V1_SIZE_PL
    tgBytes = audioData[idPos:idPos + ID3V1_SIZE]

    #add coverage for id3v1
    integrityHandler.addCoverage(idPos, plPos - idPos + plLen)

    integrityHandler.addReport("INFO", "Id3v1", "Id3v1Tag", f"File does contain {ID3V1_ID.decode()}-Tag at position {idPos}.")
    return {
        "idPos": idPos,
        "plPos": plPos,
        "plLen": plLen,
        "data": {
            "title": tgBytes[3:33].rstrip(b"\x00\x20").decode(errors = "ignore"),
            "artist": tgBytes[33:63].rstrip(b"\x00\x20").decode(errors = "ignore"),
            "album": tgBytes[63:93].rstrip(b"\x00\x20").decode(errors = "ignore"),
            "year": tgBytes[93:97].decode(errors = "ignore"),
            "comment": tgBytes[97:125].rstrip(b"\x00\x20").decode(errors = "ignore"),
            "track": None if tgBytes[125:127] == b"\x00\x00" else ord(tgBytes[126:127]),
            "genre": mp3utils.matchId3v1genre(tgBytes[127:128])
        }
    }
def identifyId3v2(audioData, integrityHandler): #implements id3v2.3
    #TODO [#1]: version distinction here...

    global ID3V2_ID

    #search for 'ID3' at position 0 which is the id3v2 identifier
    idPos = audioData.find(ID3V2_ID, 0)

    #if tag not found, abort
    if idPos == -1:
        integrityHandler.addReport("INFO", "Id3v2", "NotFound", f"File does not contain {ID3V2_ID.decode()}-Tag.")
        return None

    if idPos != 0:
        integrityHandler.addReport("INFO", "Id3v2", "NotFound", f"File does not contain {ID3V2_ID.decode()}-Tag.")
        return None
        integrityHandler.addReport("WARNING", "Id3v2", "UnidentifiedDataPriorTag", f"Found {idPos} bytes prior {ID3V2_ID.decode()}-Tag.")

    plPos = idPos + 10

    #check if payload data is available
    if plPos > len(audioData):
        plLen = len(audioData) - plPos
        integrityHandler.addReport("ERROR", "Id3v2", "UnexpectedEof", f"Unexpected EOF after {ID3V2_ID.decode()}-Tag.")
        return {
            "idPos": idPos,
            "plPos": plPos,
            "plLen": plLen
        }

    #gather id3v2 header bytes
    tgHeaderBytes = audioData[idPos:plPos]

    #match fields
    ver = mp3utils.matchId3v2version(tgHeaderBytes[3:5])
    flags = mp3utils.matchId3v2flags(tgHeaderBytes[5:6])
    plLen = mp3utils.matchId3v2size(tgHeaderBytes[6:10])

    #add coverage info for id3v2 header
    integrityHandler.addCoverage(idPos, plPos - idPos)

    #TODO [#2]: validate information stored in 'flags'

    tgData = []

    tgIdPos = plPos
    plPosEnd = plPos + plLen
    _done = False
    while not _done:
        tgPlPos = tgIdPos + 10

        #check if still in bounds
        if tgPlPos > plPosEnd:
            _done = True
            continue

        #gather field header bytes
        tgFieldHeader = audioData[tgIdPos:tgPlPos]

        #match fields
        tgId = tgFieldHeader[0:4]
        tgPlLen = int.from_bytes(tgFieldHeader[4:8], byteorder = "big")
        tgFlags = " ".join([byteToBits(tgFieldHeader[8:9]), byteToBits(tgFieldHeader[9:10])]) #TODO [#3]: parse here...

        #check if padding is reached
        if tgId == b"\x00\x00\x00\x00" and tgPlLen == 0:
            #check for data in padding area
            paddingData = audioData[tgIdPos:plPosEnd].strip(b"\x00")
            if len(paddingData) == 0:
                #if valid mark as identified
                integrityHandler.addCoverage(tgIdPos, plPosEnd - tgIdPos)
            else:
                integrityHandler.addReport("WARNING", "Id3v2", "NonEmptyPadding", f"Unexpected data found in padding area at position {tgIdPos}: {paddingData}")

            _done = True
            continue

        tgId = tgId.decode(errors = "ignore")
        tgData.append({
            "tgIdPos": tgIdPos,
            "tgPlPos": tgPlPos,
            "tgPlLen": tgPlLen,
            "tgId": tgId,
            "tgFlags": tgFlags, 
            "tgContent": mp3utils.formatId3v2content(tgId, audioData[tgPlPos:tgPlPos + tgPlLen])
        })

        #add coverage
        integrityHandler.addCoverage(tgIdPos, tgPlPos - tgIdPos + tgPlLen)

        #setup next
        tgIdPos = tgPlPos + tgPlLen

    integrityHandler.addReport("INFO", "Id3v2", "Id3v2Tag", f"File does contain {ID3V2_ID.decode()}-Tag at position {idPos}.")
    return {
        "idPos": idPos,
        "plPos": plPos,
        "plLen": plLen,
        "version": ver,
        "flags": flags,
        "data": tgData
    }
def identifyFrames(audioData, integrityHandler, defaultOffset):
    frData = []

    _v1l2bmInvalids = 0 #counts invalid frames for mpeg version 1 layer 2
    _stegzSignatures = [] #holds positions of stegz manipulated frames

    searchOffset = defaultOffset
    _done = False
    while not _done:
        #check if search is still in bounds
        if searchOffset > len(audioData):
            _done = True
            continue

        #TODO [#4]: also check for vbr headers here...

        #search for 11111111
        frIdPos = audioData.find(b"\xff", searchOffset)

        #abort if no further match
        if frIdPos == -1:
            _done = True
            continue
        
        frPlPos = frIdPos + 4

        #check if frame header is still in bounds
        if frPlPos > len(audioData):
            _done = True
            continue

        frHeaderBits = [
            byteToBits(audioData[frIdPos + 0:frIdPos + 1]),
            byteToBits(audioData[frIdPos + 1:frIdPos + 2]),
            byteToBits(audioData[frIdPos + 2:frIdPos + 3]),
            byteToBits(audioData[frIdPos + 3:frIdPos + 4])
        ]

        #check if syncword is complete
        if not frHeaderBits[1][0:3] == "111":
            searchOffset = frIdPos + 2
            continue

        #read frame header
        bitrate = mp3utils.matchFrameBitrate(frHeaderBits[2][0:4], frHeaderBits[1][3:5], frHeaderBits[1][5:7])
        samplerate = mp3utils.matchFrameSamplerate(frHeaderBits[2][4:6], frHeaderBits[1][3:5])
        padding = mp3utils.matchFramePadding(frHeaderBits[2][6:7])

        #calculate frame data length
        frSamples = mp3utils.samplesPerFrame(frHeaderBits[1][3:5], frHeaderBits[1][5:7])
        frPlLen = (frSamples * bitrate) / (8 * samplerate)
        
        if padding:
            frPlLen = math.ceil(frPlLen)
        else:
            frPlLen = math.floor(frPlLen)

        # list payload data as bitstring, i.e the audio data of a frame excluding the header, up until the next frames header
        # if the list comprehension seems hard to understand: works similar to `frHeaderBits`
        #frAudioBits = [byteToBits(audioData[frPlPos + n_bytes:frPlPos + n_bytes+1]) for n_bytes in range(frPlLen-4)]
        frAudioBits = []
        for n_bytes in range(frPlLen-4):
            try:
                frAudioBits.append(byteToBits(audioData[frPlPos + n_bytes:frPlPos + n_bytes + 1]))
            #! this might catch TypeErrors other than an empty bitstring
            except TypeError:
                print(f"Empty byte at position: {frPlPos + n_bytes}")
                frAudioBits.append("---------")
                
        # list payload data as hexstring, i.e the audio data of a frame excluding the header, up until the next frames header
        # if the list comprehension seems hard to understand: works similar to `frHeaderHex`
        frAudioHex = []
        for n_bytes in range(frPlLen-4):
            frAudioHex.append(audioData[frPlPos + n_bytes:frPlPos + n_bytes + 1].hex())
        # replace empty hex "" parts with "--" for better readability, empty strings are hard to count
        # use whole list slice to do in-place
        frAudioHex[:] = ["--" if hex == "" else hex for hex in frAudioHex]

        nextFrame = {
            "frIdPos": frIdPos,
            "frPlPos": frPlPos,
            "frPlLen": frPlLen,
            "frSamples": frSamples,
            "frHeaderBits": " ".join(frHeaderBits),
            "version": mp3utils.matchFrameMpegVersion(frHeaderBits[1][3:5]),
            "layer": mp3utils.matchFrameLayer(frHeaderBits[1][5:7]),
            "crc": mp3utils.matchFrameCrc(frHeaderBits[1][7:8]),
            "bitrate": bitrate,
            "samplerate": samplerate,
            "padding": padding,
            "private": mp3utils.matchFramePrivate(frHeaderBits[2][7:8]),
            "mode": mp3utils.matchFrameMode(frHeaderBits[3][0:2]),
            "modeExt": mp3utils.matchFrameModeExt(frHeaderBits[3][2:4], frHeaderBits[3][0:2], frHeaderBits[1][5:7]),
            "copyright": mp3utils.matchFrameCopyright(frHeaderBits[3][4:5]),
            "original": mp3utils.matchFrameOriginal(frHeaderBits[3][5:6]),
            "emphasis": mp3utils.matchFrameEmphasis(frHeaderBits[3][6:8]),
            "audioBitstring": " ".join(frAudioBits),
            "audioHexstring": " ".join(frAudioHex)
        }
        frData.append(nextFrame)

        #check for stegz signature
        if audioData[frIdPos + 36:frIdPos + 40] == b"XXXX":
            _stegzSignatures.append(frIdPos + 36)

        #check allowed combinations of bitrate and mode in mpeg v1 layer 2
        if nextFrame["version"] == "1" and nextFrame["layer"] == "2":
            match nextFrame["bitrate"]:
                case 32000 | 48000 | 56000 | 80000:
                    if nextFrame["mode"] != "singleChannel":
                        _v1l2bmInvalids = _v1l2bmInvalids + 1
                case 224000 | 256000 | 320000 | 384000:
                    if nextFrame["mode"] == "singleChannel":
                        _v1l2bmInvalids = _v1l2bmInvalids + 1
                case _:
                    pass

        #add coverage
        integrityHandler.addCoverage(frIdPos, frPlLen)

        #prepare next search
        searchOffset = frIdPos + frPlLen

    if _v1l2bmInvalids != 0:
        integrityHandler.addReport("ERROR", "MpegFrames", "BitrateModeCombinationInvalid", f"Found {_v1l2bmInvalids} invalid frames, as there are forbidden combinations of bitrate and mode in mpeg version 1 layer 2.")
    if len(_stegzSignatures) > 0:
        integrityHandler.addReport("WARNING", "MpegFrames", "StegoSignature", f"Found potential 'stegz'-manipulation artifacts on following positions: {_stegzSignatures}!")

    return frData

######################### main #########################
def inspectMp3(inputfile):
    audioData = None
    with open(inputfile, "rb") as f:
        audioData = f.read()
    if audioData != None:
        integrityHandler = mp3utils.IntegrityHandler(audioData)

        #parse id3v2.3/4
        id3v2tag = identifyId3v2(audioData, integrityHandler)

        #parse mpeg frames
        frameOffset = 0 if id3v2tag == None else id3v2tag["plPos"] + id3v2tag["plLen"]
        frameData = identifyFrames(audioData, integrityHandler, frameOffset)

        #search for id3v1 at the end
        id3v1tagOffset = 0 if len(frameData) == 0 else frameData[-1]["frIdPos"] + frameData[-1]["frPlLen"]
        id3v1tag = identifyId3v1(audioData, integrityHandler, id3v1tagOffset)

        #determine uncovered data
        unidentifiedData = integrityHandler.getUncoveredData(integrityHandler)
        if len(unidentifiedData["unidentified"]) != 0:
            integrityHandler.addReport("WARNING", "CoverageError", "UnidentifiedData", f"Encountered {len(unidentifiedData['unidentified'])} unidentified data segments in file.")

        return {
            "file": pathlib.Path(inputfile).name,
            "size": len(audioData),
            "info": integrityHandler.getReportData(),
            "mp3tags": {"id3v1.1": id3v1tag, "id3v2": id3v2tag},
            "mp3frames": {
                "frames": len(frameData),
                "fields": mp3utils.evaluateFrames(audioData, frameData, integrityHandler),
                "data": frameData
            },
            "unidentifiedData": unidentifiedData
        }
    return {
        "file": pathlib.Path(inputfile).name,
        "size": 0
    }
def printHelp():
    print("mp3header.py -i <inputFile> -o <outputFile>")
def main(argv):
    inputfile = ""
    outputfile = ""
    try:
        opts, args = getopt.getopt(argv, "hi:o:", [])
    except getopt.GetoptError:
        printHelp()
        sys.exit(99)
    for opt, arg in opts:
        if opt == "-h":
            printHelp()
            sys.exit(99)
        elif opt in ("-i"):
            inputfile = arg
        elif opt in ("-o"):
            outputfile = arg
    if len(inputfile) == 0 or len(outputfile) == 0:
        printHelp()
        sys.exit(99)

    #inspect mp3 file
    
    if pathlib.Path(inputfile).exists():
        print(f"Inspecting '{pathlib.Path(inputfile).resolve()}'...")
        mp3data = inspectMp3(inputfile) #returns serializable dictionary

        with open(outputfile, "w") as f:
            json.dump(mp3data, f)
            print(f"Data written to '{pathlib.Path(outputfile).resolve()}'.")
    else:
        print(f"Could not find input file '{pathlib.Path(inputfile).resolve()}'!")
if __name__ == "__main__":
   main(sys.argv[1:])
