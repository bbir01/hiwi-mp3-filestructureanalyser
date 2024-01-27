### Build/Dependencies
- docker engine is required (see https://docs.docker.com/engine/install/ for installation instructions)
- use `./build` to build the image
### Usage
- IMPORTANT: all io-related files must be stored in `io` directory, as this path will be forwarded to the docker environment (see example below)!
- syntax: `./mp3filestructureanalyser [-h] -i INPUT [-o OUTPUT] [-d] [-f]`
- the INPUT file has to be the MP3 file to be analysed
- the (optional) OUTPUT will be a JSON file with a detailed description of the file-structure
- use `-d` flag to include mpeg frame data in output JSON
- use `-f` flag to enable overwriting of output path
### Example
- `./mp3filestructureanalyser -i io/Sine30s.VBR.mp3 -o io/Sine30s.VBR.mp3.json`
### Credits
- MP3 decoder by tomershay100 (https://github.com/tomershay100/mp3-steganography-lib)
