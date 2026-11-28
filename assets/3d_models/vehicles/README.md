# KTM 390 Adventure - 3D Model Generator

This directory contains a Python script to generate a complete KTM 390 Adventure motorcycle model in Blender.

## 📋 What's Included

The generator creates **all major components** from the reference image:

### Hierarchy Structure
- **Root_Bike**
  - Front_Wheel (with tire, rim, spokes, brake disc)
  - Rear_Wheel (with tire, rim, spokes, brake disc)
  - Main_Frame (orange trellis frame tubes)
  - Engine (cylinder, head, oil pan, crankcase, skid plate)
  - Fuel_Tank (with cap)
  - Seat
  - Front_Fork (USD fork with triple clamps, fender)
  - Rear_Shock (monoshock with spring, reservoir)
  - Swingarm
  - Drive_Chain (front/rear sprockets, chain links)
  - Exhaust (header, mid pipe, muffler, tip)
  - Radiator (core, guard, coolant hoses)
  - Steering_Assembly (handlebars, grips, mirrors, controls)
  - Headlight (housing, lens, tower, number plate)
  - Windscreen
  - Bodywork (side panels, shrouds)
  - Tail_Assembly (fender, subframe, tail section)
  - Lights (tail, turn signals, license plate light)
  - Brake_Assembly_Front
  - Brake_Assembly_Rear
  - Footpegs (rider & passenger)
  - Side_Stand
  - Dashboard (instrument cluster, LCD screen)

### Materials
- **KTM Orange** - Signature orange for tank, frame, shrouds
- **Black Plastic** - Seat, controls, body parts
- **Chrome** - Fork tubes, fittings
- **Rubber** - Tires, grips
- **Metal** - Engine, swingarm, frame parts
- **Glass** - Windscreen, mirrors, headlight
- **Red** - Tail light
- **Yellow** - Headlight, turn signals

## 🚀 How to Generate the Model

### Method 1: Run in Blender (Recommended)

1. Open Blender
2. Go to: `Scripting` workspace
3. Open the script: `ktm_390_adventure_generator.py`
4. Click `Run Script` button (or press Alt+P)
5. The model will be generated and automatically saved as `KTM_390_Adventure.blend`

### Method 2: Command Line

```bash
# Navigate to this directory
cd "assets/3d_models/vehicles"

# Make the shell script executable
chmod +x generate_bike.sh

# Run the generator
./generate_bike.sh
```

Or run Blender directly:

```bash
blender --background --python ktm_390_adventure_generator.py
```

## 📐 Model Specifications

- **Scale**: Real-world proportions (metric units)
- **Polycount**: Optimized base meshes (~15K-25K polygons total)
- **Format**: Blender native (.blend)
- **Render Engine**: Cycles (configured)
- **Dimensions**: Approximately 2.2m length × 0.9m width × 1.2m height

## 🎨 Next Steps for Refinement

After generating the base mesh, you can:

1. **Add Subdivision Surface Modifiers** for smoother geometry
2. **Refine Engine Details** - add cooling fins, engine cover details
3. **Add Text & Decals** - KTM logo, "390", number plates
4. **Enhance Texturing** - add wear, dirt, scratches with texture painting
5. **Improve Wheels** - add more spoke detail, brake disc patterns
6. **Add Small Details**:
   - Bolts and fasteners
   - Cable routing
   - Brake lines
   - Suspension adjustment knobs
   - Instrument cluster details
7. **Rig for Animation** (optional):
   - Steering rotation
   - Suspension compression
   - Wheel rotation
   - Brake/clutch lever movement

## 🔧 Customization

Edit the Python script to:
- Adjust colors: Modify material RGB values
- Change scale: Multiply location/size values
- Add/remove components: Comment out sections
- Adjust proportions: Modify size and scale parameters

## 📊 Technical Notes

- All components are properly parented for easy manipulation
- Empty objects used for logical grouping (easy to move/rotate assemblies)
- Materials use PBR (Physically Based Rendering) workflow
- Scene includes camera and lighting setup for preview rendering
- Viewport set to Material Preview mode by default

## 🎮 Godot Export

To use this model in your Godot game:

1. In Blender, select the objects you want to export
2. File → Export → glTF 2.0 (.glb)
3. Export settings:
   - Format: glTF Binary (.glb)
   - Include: Selected Objects
   - Transform: +Y Up
   - Geometry: Apply Modifiers ✓
4. Save to your Godot project's assets folder
5. Import in Godot and configure collision shapes

## 📝 License

This 3D model generator is part of the ManaOoru project. Based on the KTM 390 Adventure reference for game asset creation purposes.

## 🐛 Troubleshooting

**Issue**: Script fails to run
- Make sure you have Blender 2.8 or higher installed
- Check that the Python script has no syntax errors

**Issue**: Model looks wrong
- Check that all materials loaded correctly
- Try switching viewport shading mode (Z key in Blender)

**Issue**: Can't save the file
- Make sure you have write permissions in this directory
- Try saving manually: File → Save As

## 🤝 Contributing

Feel free to enhance this generator:
- Add more detailed geometry
- Improve materials
- Add more bike variants (390 Duke, 790 Adventure, etc.)
- Create animation rigs

---

**Created**: Based on KTM 390 Adventure exploded view reference
**Generator Version**: 1.0
**Compatible**: Blender 2.8+, Godot 4.x
