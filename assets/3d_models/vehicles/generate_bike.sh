#!/bin/bash

# KTM 390 Adventure Generator Script
# Runs the Python generator in Blender and saves the result

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
OUTPUT_FILE="$SCRIPT_DIR/KTM_390_Adventure.blend"

echo "🏍️  Generating KTM 390 Adventure in Blender..."
echo "Output: $OUTPUT_FILE"

# Run Blender in background with the Python script
blender --background --python "$SCRIPT_DIR/ktm_390_adventure_generator.py" --render-output //render_ --render-format PNG -- --save-as "$OUTPUT_FILE"

# Alternative method if above doesn't work - saves directly in script
if [ ! -f "$OUTPUT_FILE" ]; then
    echo "Trying alternative save method..."
    blender --background --python "$SCRIPT_DIR/ktm_390_adventure_generator.py" -noaudio
fi

if [ -f "$OUTPUT_FILE" ]; then
    echo "✅ Bike model created successfully!"
    echo "📁 Open in Blender: $OUTPUT_FILE"
else
    echo "⚠️  Could not save .blend file automatically."
    echo "Please run this command manually:"
    echo "blender --python $SCRIPT_DIR/ktm_390_adventure_generator.py"
    echo "Then save the file manually with Ctrl+S"
fi
