#!/bin/bash 
# Usage: ./script.sh steve red-space house
# Betcha this would run even faster if this whole directory was on a RAMdisk


SKIN=$1
BACKGROUND=$2
DANCE=$3

NAME=${SKIN}_${BACKGROUND}_${DANCE}

# This is where we render using Movies:
echo "# Running Python Script (Takes 15minutes be patient)"
date
# disable buffering
time stdbuf -oL python3.10 -u dance_robot.py \
  --movie ${NAME}-nosound \
  --skin $SKIN \
  --dance $DANCE \
  --background ${BACKGROUND}.png |\
  stdbuf -oL grep -v Fra: |\
  stdbuf -oL grep -v Time: |\
  stdbuf -oL grep -v "Append frame .*[1-9]$" |\
  stdbuf -oL tr -s '\n'
date
  
if [ $? -ne 0 ]; then
    echo "#Python Script failed, exiting."
    exit 1
fi
date
echo Adding music and upscaling.
time ffmpeg -i movies/${NAME}-nosound.mp4 -i music/${DANCE}.mp3 \
       -vf "scale=1080:1920" -c:v libx264 -crf 23 -preset veryfast -c:a aac \
       -strict experimental -b:a 192k -shortest \
       movies/${NAME}.mp4
rm movies/${NAME}-nosound.mp4
date

echo Done with ${NAME}.mp4

exit # Done with this part 



# This is where we render using PNG frames:
echo "# Running Python Script"
python3 dance_robot.py \
  --png $NAME \
  --skin $SKIN \
  --dance $DANCE \
  --background $BACKGROUND
  
if [ $? -ne 0 ]; then
    echo "#Python Script failed, exiting."
    exit 1
fi

echo Adding music and upscaling.
ffmpeg -framerate 30 -i png_frames/$NAME/frame_%04d.png -i music/${DANCE}.mp3 \
       -vf "scale=1080:1920" -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest \
       ${NAME}.mp4

rm -r png_frames/$NAME

exit # Done with this part 



# This is the old movie rendering code used for testing containers
echo Running Python Script
python3 dance_robot.py --movie output

echo Adding music and upscaling.
ffmpeg -i movies/output.mp4 -i music/StrawberryMafia-NotLockedp.mp3 \
       -vf "scale=1080:1920" -c:v libx264 -crf 23 -preset veryfast -c:a aac \
       -strict experimental -b:a 192k -shortest movies/output_video.mp4
rm movies/output.mp4

echo Done

exit

Time: script rendering PNG frames:
real    2m2.625s
user    4m16.811s
sys     0m5.177s

Time: ffmpeg from png_frames:
real    0m18.196s
user    2m17.968s
sys     0m1.599s

Time: script rendering movie:
real    1m19.656s
user    4m15.907s
sys     0m4.989s

Time: ffmpeg from movie:
real    0m7.959s
user    0m49.393s
sys     0m1.184s

