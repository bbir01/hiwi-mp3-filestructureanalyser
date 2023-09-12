#################### License #########################################
#
# BSD-3-Clause / “New BSD License”
#
# Copyright 2023 Otto-von-Guericke University Magdeburg, Advanced Multimedia and Security Lab (AMSL), Christian Kraetzer, Bernhard Birnbaum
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


#mpeg utilities

######################### general static functions #########################
def byteToBits(byte): #convert 1-byte-long-string to 8-bit-string
    return bin(ord(byte))[2:].rjust(8, '0')
def convertUnicodeString(byteString): #convert unicode string
    return byteString.split(b"\xff\xfe")[-1].replace(b"\x00", b"").decode(errors = "ignore")
def normalizeDict(_dict, _props, n): #divide values (given by keys) by n
    for p in _props:
        _dict[p] = _dict[p] / n
def min_(val1, val2): #returns smaller value
    if val1 < val2: return val1
    return val2
def max_(val1, val2): #returns bigger value
    if val1 > val2: return val1
    return val2

######################### mpeg frames header matches #########################
def matchFrameMpegVersion(mpegVersionBits):
    match mpegVersionBits:
        case "11": return "1"
        case "10": return "2"
        case "00": return "2.5"
        case _: return "_invalid"
def matchFrameLayer(layerBits):
    match layerBits:
        case "11": return "1"
        case "10": return "2"
        case "01": return "3"
        case _: return "_invalid"
def matchFrameCrc(crcBit):
    return crcBit == "0"
def matchFrameBitrate(bitrateBits, mpegVersionBits, layerBits):
    match mpegVersionBits:
        case "11": #MPEGv1
            match layerBits:
                case "11": return matchBitrate11(bitrateBits) #Layer 1
                case "10": return matchBitrate12(bitrateBits) #Layer 2
                case "01": return matchBitrate13(bitrateBits) #Layer 3
                case _: return -1
        case "10" | "00": #MPEGv2/MPEGv2.5
            match layerBits:
                case "11": return matchBitrate21(bitrateBits) #Layer 1
                case "10" | "01": return matchBitrate22(bitrateBits) #Layer 2 and 3
                case _: return -1
        case _: return -1
def matchFrameSamplerate(samplerateBits, mpegVersionBits):
    match mpegVersionBits:
        case "11": #MPEGv1
            match(samplerateBits):
                case "00": return 44100
                case "01": return 48000
                case "10": return 32000
                case _: return -1
        case "10": #MPEGv2
            match(samplerateBits):
                case "00": return 22050
                case "01": return 24000
                case "10": return 16000
                case _: return -1
        case "00": #MPEGv2.5
            match(samplerateBits):
                case "00": return 11025
                case "01": return 12000
                case "10": return 8000
                case _: return -1
        case _: return -1
def matchFramePadding(paddingBit):
    return paddingBit == "1"
def matchFramePrivate(privateBit):
    return privateBit == "1"
def matchFrameMode(modeBits):
    match modeBits:
        case "00": return "stereo"
        case "01": return "jointStereo"
        case "10": return "dualChannel"
        case "11": return "singleChannel"
        case _: return "_invalid"
def matchFrameModeExt(modeExtBits, modeBits, layerBits):
    if modeBits == "01": #only used if channel is joint stereo
        match layerBits:
            case "11" | "10": #layer 1 or 2
                match modeExtBits:
                    case "00": return "bands=4-31"
                    case "01": return "bands=8-31"
                    case "10": return "bands=12-31"
                    case "11": return "bands=16-31"
                    case _: return "_invalid"
            case "01": #layer 3
                match modeExtBits:
                    case "00": return "intensityStereo=off,msStereo=off"
                    case "01": return "intensityStereo=on,msStereo=off"
                    case "10": return "intensityStereo=off,msStereo=on"
                    case "11": return "intensityStereo=on,msStereo=on"
                    case _: return "_invalid"
            case _: return "_invalid"
    else: return None
def matchFrameCopyright(copyrightBit):
    return copyrightBit == "1"
def matchFrameOriginal(originalBit):
    return originalBit == "1"
def matchFrameEmphasis(emphasisBits):
    match emphasisBits:
        case "00": return "None"
        case "01": return "50/15ms"
        case "11": return "CCIT_J.17"
        case _: return "_invalid"

def matchBitrate11(bitrateBits):
    match bitrateBits:
        case "0000": return "free"
        case "0001": return 32000
        case "0010": return 64000
        case "0011": return 96000
        case "0100": return 128000
        case "0101": return 160000
        case "0110": return 192000
        case "0111": return 224000
        case "1000": return 256000
        case "1001": return 288000
        case "1010": return 320000
        case "1011": return 352000
        case "1100": return 384000
        case "1101": return 416000
        case "1110": return 448000
        case _: return "_invalid"
def matchBitrate12(bitrateBits):
    match bitrateBits:
        case "0000": return "free"
        case "0001": return 32000
        case "0010": return 48000
        case "0011": return 56000
        case "0100": return 64000
        case "0101": return 80000
        case "0110": return 96000
        case "0111": return 112000
        case "1000": return 128000
        case "1001": return 160000
        case "1010": return 192000
        case "1011": return 224000
        case "1100": return 256000
        case "1101": return 320000
        case "1110": return 384000
        case _: return "_invalid"
def matchBitrate13(bitrateBits):
    match bitrateBits:
        case "0000": return "free"
        case "0001": return 32000
        case "0010": return 40000
        case "0011": return 48000
        case "0100": return 56000
        case "0101": return 64000
        case "0110": return 80000
        case "0111": return 96000
        case "1000": return 112000
        case "1001": return 128000
        case "1010": return 160000
        case "1011": return 192000
        case "1100": return 224000
        case "1101": return 256000
        case "1110": return 320000
        case _: return "_invalid"
def matchBitrate21(bitrateBits):
    match bitrateBits:
        case "0000": return "free"
        case "0001": return 32000
        case "0010": return 48000
        case "0011": return 56000
        case "0100": return 64000
        case "0101": return 80000
        case "0110": return 96000
        case "0111": return 112000
        case "1000": return 128000
        case "1001": return 144000
        case "1010": return 160000
        case "1011": return 176000
        case "1100": return 192000
        case "1101": return 224000
        case "1110": return 256000
        case _: return "_invalid"
def matchBitrate22(bitrateBits):
    match bitrateBits:
        case "0000": return "free"
        case "0001": return 8000
        case "0010": return 16000
        case "0011": return 24000
        case "0100": return 32000
        case "0101": return 40000
        case "0110": return 48000
        case "0111": return 56000
        case "1000": return 64000
        case "1001": return 80000
        case "1010": return 96000
        case "1011": return 112000
        case "1100": return 128000
        case "1101": return 144000
        case "1110": return 160000
        case _: return "_invalid"

def samplesPerFrame(mpegVersionBits, layerBits):
    match layerBits:
        case "11": return 384 #layer 1
        case "10": return 1152 #layer 2
        case "01": #layer 3
            match mpegVersionBits:
                case "11": return 1152 #mpeg v1
                case "10" | "00": return 576 #mpeg v2/2.5
                case _: return 0
        case _: return 0

######################### mpeg frames header evaluation #########################
def evaluateFrames(audioData, frameData, integrityHandler):
    #initialize default values to evaluation dictionary
    samplesInfo = {"min": float("inf"), "max": float("-inf"), "avg": 0}
    mpegVersionInfo = {"1": 0, "2": 0, "2.5": 0, "_invalid": 0}
    layerInfo = {"1": 0, "2": 0, "3": 0, "_invalid": 0}
    crcInfo = {str(True): 0, str(False): 0}
    bitrateInfo = {"min": float("inf"), "max": float("-inf"), "avg": 0}
    samplerateInfo = {"min": float("inf"), "max": float("-inf"), "avg": 0}
    paddingInfo = {str(True): 0, str(False): 0}
    privateInfo = {str(True): 0, str(False): 0}
    modeInfo = {"stereo": 0, "jointStereo": 0, "dualChannel": 0, "singleChannel": 0, "_invalid": 0}
    modeExtInfo = {"None": 0, "bands=4-31": 0, "bands=8-31": 0, "bands=12-31": 0, "bands=16-31": 0, "intensityStereo=off,msStereo=off": 0, "intensityStereo=on,msStereo=off": 0, "intensityStereo=off,msStereo=on": 0, "intensityStereo=on,msStereo=on": 0, "_invalid": 0}
    copyrightInfo = {str(True): 0, str(False): 0}
    originalInfo = {str(True): 0, str(False): 0}
    emphasisInfo = {"None": 0, "50/15ms": 0, "CCIT_J.17": 0, "_invalid": 0}

    for f in frameData:
        samplesInfo["avg"] += f["frSamples"]
        samplesInfo["min"] = min_(f["frSamples"], samplesInfo["min"])
        samplesInfo["max"] = max_(f["frSamples"], samplesInfo["max"])

        mpegVersionInfo[f["version"]] += 1
        layerInfo[f["layer"]] += 1
        crcInfo[str(f["crc"])] += 1

        bitrateInfo["avg"] += f["bitrate"]
        bitrateInfo["min"] = min_(f["bitrate"], bitrateInfo["min"])
        bitrateInfo["max"] = max_(f["bitrate"], bitrateInfo["max"])

        samplerateInfo["avg"] += f["samplerate"]
        samplerateInfo["min"] = min_(f["samplerate"], samplerateInfo["min"])
        samplerateInfo["max"] = max_(f["samplerate"], samplerateInfo["max"])

        paddingInfo[str(f["padding"])] += 1
        privateInfo[str(f["private"])] += 1

        modeInfo[f["mode"]] += 1
        modeExtInfo["None" if f["modeExt"] == None else f["modeExt"]] += 1

        copyrightInfo[str(f["copyright"])] += 1
        originalInfo[str(f["original"])] += 1

        emphasisInfo[f["emphasis"]] += 1

    normalizeDict(samplesInfo, ["avg"], len(frameData))
    normalizeDict(mpegVersionInfo, list(mpegVersionInfo.keys()), len(frameData))
    normalizeDict(layerInfo, list(layerInfo.keys()), len(frameData))
    normalizeDict(crcInfo, [str(True), str(False)], len(frameData))
    normalizeDict(bitrateInfo, ["avg"], len(frameData))
    normalizeDict(samplerateInfo, ["avg"], len(frameData))
    normalizeDict(paddingInfo, list(paddingInfo.keys()), len(frameData))
    normalizeDict(privateInfo, list(privateInfo.keys()), len(frameData))
    normalizeDict(modeInfo, list(modeInfo.keys()), len(frameData))
    normalizeDict(modeExtInfo, list(modeExtInfo.keys()), len(frameData))
    normalizeDict(copyrightInfo, list(copyrightInfo.keys()), len(frameData))
    normalizeDict(originalInfo, list(originalInfo.keys()), len(frameData))
    normalizeDict(emphasisInfo, list(emphasisInfo.keys()), len(frameData))

    #integrity checks
    if samplesInfo["min"] != samplesInfo["max"]:
        integrityHandler.addReport("ERROR", "MpegFrames", "SampleInconsistency", f"Expected uniform amount of samples per frame, but found values in range {int(samplesInfo['min'])} to {int(samplesInfo['max'])}.")
    if mpegVersionInfo["1"] != 1 and mpegVersionInfo["2"] != 1 and mpegVersionInfo["2.5"] != 1:
        integrityHandler.addReport("ERROR", "MpegFrames", "VersionError", f"Mpeg version is inconsistent.")
    if layerInfo["1"] != 1 and layerInfo["2"] != 1 and layerInfo["3"] != 1:
        integrityHandler.addReport("ERROR", "MpegFrames", "LayerError", f"Mpeg layer is inconsistent.")
    #TODO [#5]: validate crc checksum if provided...
    if bitrateInfo["min"] == bitrateInfo["max"]:
        integrityHandler.addReport("INFO", "MpegFrames", "CBR", f"File uses a constant bitrate of {int(bitrateInfo['avg'])} bps.")
    else:
        integrityHandler.addReport("INFO", "MpegFrames", "VBR", f"File uses a variable bitrate of {round(bitrateInfo['avg'], 3)} bps on average.")
    if samplerateInfo["min"] != samplerateInfo["max"]:
        integrityHandler.addReport("INFO", "MpegFrames", "VariableSamplerate", f"File uses a variable (unusual) samplerate of {round(bitrateInfo['avg'], 3)} Hz on average.")
    if paddingInfo["False"] != 1:
        integrityHandler.addReport("INFO", "MpegFrames", "Padding", f"Padding used in {round(paddingInfo['True'] * 100, 3)}% of frames.") 
    #TODO [#6]: implement pending checks here...

    return {
        "samples": samplesInfo,
        "mpegVersion": mpegVersionInfo,
        "layer": layerInfo,
        "crc": crcInfo,
        "bitrate": bitrateInfo,
        "samplerate": samplerateInfo,
        "padding": paddingInfo,
        "private": privateInfo,
        "mode": modeInfo,
        "modeExt": modeExtInfo,
        "copyright": copyrightInfo,
        "original": originalInfo,
        "emphasis": emphasisInfo
    }

######################### id3 tag matches #########################
def matchId3v1genre(genreByte):
    genre_number = ord(genreByte)
    genre_mapping = {
        0: 'Blues', 1: 'Classic Rock', 2: 'Country', 3: 'Dance', 4: 'Disco',
        5: 'Funk', 6: 'Grunge', 7: 'Hip-Hop', 8: 'Jazz', 9: 'Metal',
        10: 'New Age', 11: 'Oldies', 12: 'Other', 13: 'Pop', 14: 'R&B',
        15: 'Rap', 16: 'Reggae', 17: 'Rock', 18: 'Techno', 19: 'Industrial',
        20: 'Alternative', 21: 'Ska', 22: 'Death Metal', 23: 'Pranks', 24: 'Soundtrack',
        25: 'Euro-Techno', 26: 'Ambient', 27: 'Trip-Hop', 28: 'Vocal', 29: 'Jazz+Funk',
        30: 'Fusion', 31: 'Trance', 32: 'Classical', 33: 'Instrumental', 34: 'Acid',
        35: 'House', 36: 'Game', 37: 'Sound Clip', 38: 'Gospel', 39: 'Noise',
        40: 'Alternative Rock', 41: 'Bass', 42: 'Soul', 43: 'Punk', 44: 'Space',
        45: 'Meditative', 46: 'Instrumental Pop', 47: 'Instrumental Rock', 48: 'Ethnic', 49: 'Gothic',
        50: 'Darkwave', 51: 'Techno-Industrial', 52: 'Electronic', 53: 'Pop-Folk', 54: 'Eurodance',
        55: 'Dream', 56: 'Southern Rock', 57: 'Comedy', 58: 'Cult', 59: 'Gangsta Rap',
        60: 'Top 40', 61: 'Christian Rap', 62: 'Pop/Funk', 63: 'Jungle', 64: 'Native American',
        65: 'Cabaret', 66: 'New Wave', 67: 'Psychedelic', 68: 'Rave', 69: 'Showtunes',
        70: 'Trailer', 71: 'Lo-Fi', 72: 'Tribal', 73: 'Acid Punk', 74: 'Acid Jazz',
        75: 'Polka', 76: 'Retro', 77: 'Musical', 78: 'Rock & Roll', 79: 'Hard Rock',
        80: 'Folk', 81: 'Folk/Rock', 82: 'National Folk', 83: 'Swing', 84: 'Fast-Fusion',
        85: 'Bebop', 86: 'Latin', 87: 'Revival', 88: 'Celtic', 89: 'Bluegrass',
        90: 'Avantgarde', 91: 'Gothic Rock', 92: 'Progressive Rock', 93: 'Psychedelic Rock', 94: 'Symphonic Rock',
        95: 'Slow Rock', 96: 'Big Band', 97: 'Chorus', 98: 'Easy Listening', 99: 'Acoustic',
        100: 'Humour', 101: 'Speech', 102: 'Chanson', 103: 'Opera', 104: 'Chamber Music',
        105: 'Sonata', 106: 'Symphony', 107: 'Booty Bass', 108: 'Primus', 109: 'Porn Groove',
        110: 'Satire', 111: 'Slow Jam', 112: 'Club', 113: 'Tango', 114: 'Samba',
        115: 'Folklore', 116: 'Ballad', 117: 'Power Ballad', 118: 'Rhythmic Soul', 119: 'Freestyle',
        120: 'Duet', 121: 'Punk Rock', 122: 'Drum Solo', 123: 'A Cappella', 124: 'Euro-House',
        125: 'Dance Hall', 126: 'Goa', 127: 'Drum & Bass', 128: 'Club-House', 129: 'Hardcore',
        130: 'Terror', 131: 'Indie', 132: 'BritPop', 133: 'Negerpunk', 134: 'Polsk Punk',
        135: 'Beat', 136: 'Christian Gangsta Rap', 137: 'Heavy Metal', 138: 'Black Metal', 139: 'Crossover',
        140: 'Contemporary Christian', 141: 'Christian Rock', 142: 'Merengue', 143: 'Salsa', 144: 'Thrash Metal',
        145: 'Anime', 146: 'JPop', 147: 'Synthpop', 148: 'Christmas', 149: 'Art Rock',
        150: 'Baroque', 151: 'Bhangra', 152: 'Big Beat', 153: 'Breakbeat', 154: 'Chillout',
        155: 'Downtempo', 156: 'Dub', 157: 'EBM', 158: 'Eclectic', 159: 'Electro',
        160: 'Electroclash', 161: 'Emo', 162: 'Experimental', 163: 'Garage', 164: 'Global',
        165: 'IDM', 166: 'Illbient', 167: 'Industro-Goth', 168: 'Jam Band', 169: 'Krautrock',
        170: 'Leftfield', 171: 'Lounge', 172: 'Math rock', 173: 'New Romantic', 174: 'Nu-Breakz',
        175: 'Post-Punk', 176: 'Post-Rock', 177: 'Psytrance', 178: 'Shoegaze', 179: 'Space Rock',
        180: 'Trop Rock', 181: 'World Music', 182: 'Neoclassical', 183: 'Audiobook', 184: 'Audio Theatre',
        185: 'Neue Deutsche Welle', 186: 'Podcast', 187: 'Indie-Rock', 188: 'G-Funk', 189: 'Dubstep',
        190: 'Garage Rock ', 191: 'Psybient', 255: 'None'
    }
    
    return genre_mapping.get(genre_number, 'Unknown')

def matchId3v2version(versionBytes):
    major = int.from_bytes(versionBytes[0:1], "big")
    minor = int.from_bytes(versionBytes[1:2], "big")
    return "2." + str(major) + "." + str(minor)
def matchId3v2flags(flagByte):
    id3FlagBits = byteToBits(flagByte)
    return {
        "unsynchronization": id3FlagBits[0] == "1",
        "extendedHeader": id3FlagBits[1] == "1",
        "experimental": id3FlagBits[2] == "1",
        "footer": id3FlagBits[3] == "1",
        "remainderClear": id3FlagBits[4:8] == "0000"
    }
def matchId3v2size(syncInt):
    byteList = [
        byteToBits(syncInt[0:1])[1:8],
        byteToBits(syncInt[1:2])[1:8],
        byteToBits(syncInt[2:3])[1:8],
        byteToBits(syncInt[3:4])[1:8]
    ]
    bitString = "0000" + "".join(byteList)
    return int(bitString, 2)
def formatId3v2content(id, data):
    match id:
        #fields to decode (text fields)
        case "TPE1" | "TPE2" | "TCOP" | "TPOS" | "TPUB" | "TCON" | "TCOM" | "TIT2" | "TALB" | "COMM" | "TRCK" | "TYER":
            return {
                "text": data.strip(b"\x00").decode(errors = "ignore") if data.find(b"\xff\xfe") == -1 else convertUnicodeString(data),
                "raw": str(data)
            }
        #fields to decode to int (number fields)
        case "TLEN":
            return {
                "num": int(data.strip(b"\x00").decode(errors = "ignore") if data.find(b"\xff\xfe") == -1 else convertUnicodeString(data)),
                "raw": str(data)
            }
        case _:
            return {
                "raw": str(data)
            }

######################### coverage and reporting #########################
class IntegrityHandler:
    def __init__(self, dataToCover):
        self.dataToCover = dataToCover
        self.coverageList = []
        self.reportList = []
    def addCoverage(self, p, l):
        self.coverageList.append((p, p + l))
    def addReport(self, rtType, rtSource, rtIdentifier, rtMessage):
        self.reportList.append({
            "type": rtType,     #report type
            "src": rtSource,    #report source
            "id": rtIdentifier, #report id
            "msg": rtMessage    #report message
        })
    def getUncoveredData(self, integrityHandler):
        uncoveredDataList = []

        t = 0
        tElement = 0
        while t < len(self.coverageList):
            tupel = self.coverageList[t]

            #check for gap
            if tElement != tupel[0]:
                #report segment
                _from = tElement
                _to = tupel[0]
                uncoveredDataList.append({
                    "region": (_from, _to),
                    "data": str(self.dataToCover[_from:_to])
                })

            tElement = tupel[1]
            t = t + 1

        #check if last is not eof yet
        if tElement != len(self.dataToCover):
            #get missing data to eof
            _from = tElement
            _to = len(self.dataToCover)
            _data = str(self.dataToCover[_from:_to])

            #check if last frame is actually broken
            if _from > _to:
                _from, _to = _to, _from
                _data = None
                integrityHandler.addReport("WARNING", "CoverageError", "StegoSignature", f"Last mpeg frame is broken, which indicates a 'mp3stego'-manipulation.")
            else:
                integrityHandler.addReport("WARNING", "CoverageError", "UnidentifiedDataAtEof", f"Found {_to - _from} unidentified bytes appended to the file.")

            #append last segment
            uncoveredDataList.append({
                "region": (_from, _to),
                "data": _data
            })
        return {
            "unidentified": uncoveredDataList,
            "data": self.coverageList
        }
    def getReportData(self):
        return self.reportList
