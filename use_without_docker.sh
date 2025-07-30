
#!/bin/bash
#
# Small script that sets up the python-env for mp3structureanalyzer 
# when desired to be used without docker
# supports single files and directories as input formats
#

GIT_REPO="git://git.code.sf.net/p/mp3filestructureanalyser/code mp3filestructureanalyser-code"
TASK="$1"
LOCATION="$2" # installing and input-audio
OUTPUT_LOCATION="$3"
ALL_PARAMETERS=("$@")

if [ "$TASK" == "" ]; then
  echo "Please provide a command, either help, run or install." 
fi

if [ "$TASK" == "install" ]; then
  echo "Installation starts." 
  if [ "$LOCATION" == "" ]; then
    LOCATION=$PWD
    echo "Installation directory set to current, being: $LOCATION." 
  fi
  git clone $GIT_REPO
  echo "Repository cloned from $GIT_REPO"
  python3 -m venv mp3structureanalyzer
  echo "Virtual Environment created."
  source mp3structureanalyzer/bin/activate 
  pip install --upgrade pip
  pip install numpy numba alive-progress texttable
  echo "dependencies installed."
fi

if [ "$TASK" == "run" ]; then
   if [ "$LOCATION" == "" ]; then
     echo "No input file or directory was provided."
     exit 0;
   fi
   
   if [[ -d $LOCATION ]]; then
     echo "A directory was provided. Each file within is processed."
     source mp3structureanalyzer/bin/activate
     for file in $LOCATION/*; do 
        if [ -f "$file" ]; then 
             BASE_NAME="$(basename $file).json"     
             STARTING_POINT=3
             if [ "$OUTPUT_LOCATION" == "" ]; then
                  OUTPUT_LOCATION_CUR="$LOCATION/$BASE_NAME"
                  STARTING_POINT=2
             else
                if [[ $OUTPUT_LOCATION == -* ]]; then
                  OUTPUT_LOCATION_CUR="$LOCATION/$BASE_NAME"
                  STARTING_POINT=2
                else OUTPUT_LOCATION_CUR="$OUTPUT_LOCATION/$BASE_NAME"
                fi
             fi
             command="python mp3filestructureanalyser-code/src/mp3filestructureanalyser.py -i $file -o $OUTPUT_LOCATION_CUR"
             # apply additional parameters if avaialble
             PARAMETER_COUNT=$#
             for i in $(seq $STARTING_POINT $PARAMETER_COUNT); do
                    result=${ALL_PARAMETERS[$i]}
                    if [[ "$result" == "-d" || "$result" == "-hex" || "$result" == "-f" ]]; then
                      result=${ALL_PARAMETERS[$i]}
                      command="$command $result"
                    fi
             done
             $command
             OUTPUT_LOCATION_CUR=""
        fi 
     done
   elif [[ -f $LOCATION ]]; then
      echo "A file was provided."
      source mp3structureanalyzer/bin/activate
      BASE_NAME=$(basename $LOCATION)
      BASE_NAME="$BASE_NAME.json"
      STARTING_POINT=3
      if [ "$OUTPUT_LOCATION" == "" ]; then
            OUTPUT_LOCATION="$LOCATION.json"
            STARTING_POINT=2
      else
          if [[ $OUTPUT_LOCATION == -* ]]; then
          OUTPUT_LOCATION="$LOCATION.json"
          STARTING_POINT=2
          else OUTPUT_LOCATION="$OUTPUT_LOCATION/$BASE_NAME"
          fi
      fi       
      command="python mp3filestructureanalyser-code/src/mp3filestructureanalyser.py -i $LOCATION -o $OUTPUT_LOCATION"

      # apply additional parameters if avaialble
      PARAMETER_COUNT=$#
      for i in $(seq $STARTING_POINT $PARAMETER_COUNT); do
            result=${ALL_PARAMETERS[$i]}
            if [[ "$result" == "-d" || "$result" == "--hex" || "$result" == "-f" ]]; then
              result=${ALL_PARAMETERS[$i]}
              command="$command $result"
            fi
      done
      $command
   else
     echo "No file or directory was provided."
   fi
fi

if [ "$TASK" == "reconstruct" ]; then
  echo "Takes a Json-File and reconstructs the mp3-file."
  source mp3structureanalyzer/bin/activate
   if [ "$LOCATION" == "" ]; then
     echo "No input file or directory was provided."
     exit 0;
   fi
   if jq empty "$3" >/dev/null 2>&1; then
    echo "The provided File isnt a valid json."
    exit 0;
   fi
    if [ "$OUTPUT_LOCATION" == "" ]; then
    OUTPUT_LOCATION="$LOCATION.mp3"
    fi
   command="python mp3filestructureanalyser-code/src/mp3filestructureanalyser.py -i $LOCATION -r -o $OUTPUT_LOCATION"
   $command
fi

if [ "$TASK" == "help" ]; then
  echo "This small script aims at helping you to work with the mp3structureanalyzer without using docker."
  echo "You have to set up the Environment before using the tool."
  echo "This can be done by utilizing the command 'install' with the optional parameter saving-location"
  echo "Like: bash use_without_docker.sh install myplace"
  echo ""
  echo ""
  echo "The tool can be started by using the run command with the mandatory argument of the input as file or as directory where the audio-files are located and the optional directory for the generated json-output-files to be stored at - otherwise they are stored at the input directory."
  echo "Additional Parameters like --hex for hex-encoding of the output, -f for overwriting the json-file and -d for including the audio-data into the json can be applied by adding them to the parameter list, when issuing the run-command."
  echo ""
  echo "bash mp3StrAnal_without_docker.sh run myaudiofile.mp3 resutling_json_files_directory -d --hex -f"
  echo ""
  echo "Furthermore the mp3structureanalyzer allows reconstructing the mp3-file from the json-file."
  echo "This can be issued by promting reconstruct and the file-location of the json-file. THe Output is then generated in the location of the json-file."
  echo "Like: bash use_without_docker.sh reconstruct myaudiofileJsonOutPut.json"
fi
exit 0;

