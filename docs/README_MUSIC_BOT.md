# Music Bot - Full Chromatic Scale Player

A MIDI-to-keyboard music bot that plays MIDI files using keyboard simulation with full chromatic scale support (white + black keys) spanning 3 octaves.

## Features

- ✅ **Full Chromatic Scale**: Supports all white and black keys across 3 octaves (36 keys total)
- 🎯 **Smart Transpose**: Automatically analyzes MIDI files and suggests optimal transpose to fit notes into playable range
- 🔄 **Octave Folding**: Intelligently folds out-of-range notes into playable octaves
- 🛑 **Safety Features**: 3-second start delay and ESC emergency stop
- 📊 **Analysis Tools**: Shows note distribution and playback statistics

## Installation

### Prerequisites

- Python 3.7 or higher
- Windows OS (uses `pyautogui` and `keyboard` libraries)

### Install Dependencies

```powershell
cd c:\Users\CRcra\Downloads\AutoHeart
pip install -r requirements.txt
```

This will install:
- `mido` - MIDI file processing
- `python-rtmidi` - MIDI backend
- `pyautogui` - Keyboard simulation
- `keyboard` - Emergency stop detection

## Key Mapping Reference

The bot maps MIDI notes to keyboard keys across 3 octaves:

### Low Octave (MIDI 48-59 / C3-B3)
| Note | Key | Note | Key |
|------|-----|------|-----|
| C3 | `,` | C#3 | `l` |
| D3 | `.` | D#3 | `;` |
| E3 | `/` | - | - |
| F3 | `o` | F#3 | `'` |
| G3 | `p` | - | - |
| A3 | `[` | - | - |
| B3 | `]` | - | - |

> **Note**: Low octave has limited black key support (only C#, D#, F#)

### Middle Octave (MIDI 60-71 / C4-B4)
| Note | Key | Note | Key |
|------|-----|------|-----|
| C4 | `z` | C#4 | `s` |
| D4 | `x` | D#4 | `d` |
| E4 | `c` | - | - |
| F4 | `v` | F#4 | `g` |
| G4 | `b` | G#4 | `h` |
| A4 | `n` | A#4 | `j` |
| B4 | `m` | - | - |

### High Octave (MIDI 72-83 / C5-B5)
| Note | Key | Note | Key |
|------|-----|------|-----|
| C5 | `q` | C#5 | `2` |
| D5 | `w` | D#5 | `3` |
| E5 | `e` | - | - |
| F5 | `r` | F#5 | `5` |
| G5 | `t` | G#5 | `6` |
| A5 | `y` | A#5 | `7` |
| B5 | `u` | - | - |

## Usage

### Basic Usage

```powershell
cd c:\Users\CRcra\Downloads\AutoHeart
python music_bot.py path/to/your/song.mid
```

### Interactive Mode

If you don't provide a file path, the bot will prompt you:

```powershell
python music_bot.py
```

### Workflow

1. **Analysis Phase**: The bot analyzes your MIDI file and shows:
   - Note range (min/max MIDI notes)
   - Suggested transpose value
   - How many notes will be playable

2. **Transpose Selection**: Choose to:
   - Use suggested transpose (press `Y`)
   - Skip transpose (press `N`)
   - Enter custom transpose value (type number)

3. **Playback**: 
   - 3-second countdown before playing
   - Press `ESC` at any time to stop
   - See statistics after playback completes

### Example Session

```
🎹 MUSIC BOT - Full Chromatic Scale (3 Octaves)
============================================================

📂 Enter MIDI file path: C:\Music\song.mid

🎵 Analyzing MIDI file: C:\Music\song.mid
📊 Note range: 55 to 79 (span: 24 semitones)
📊 Playable range: 48 to 83 (span: 35 semitones)

💡 Suggested transpose: +5 semitones
   Transposed range: 60 to 84
   Notes in playable range: 245/250 (98.0%)

❓ Use suggested transpose of +5 semitones?
   (Y)es / (N)o / Enter custom value: Y

🎹 Loading MIDI file with transpose: +5
⏱️  Starting in 3 seconds... (Press ESC to stop at any time)
   3...
   2...
   1...

🎵 Playing! Press ESC to stop.

✅ Playback complete!
   Duration: 45.2 seconds
   Notes played: 245
   Notes skipped: 5
```

## How It Works

### Smart Transpose

The bot analyzes the MIDI file to find the note range and calculates an optimal transpose value that:
- Centers the notes in the playable 3-octave range
- Maximizes the percentage of notes that can be played without folding
- Uses octave adjustments to keep transpose within ±6 semitones when possible

### Octave Folding

For notes outside the playable range (MIDI 48-83):
- **Too low**: Shifts up by octaves (+12 semitones) until in range
- **Too high**: Shifts down by octaves (-12 semitones) until in range
- **In range**: Plays the exact note including sharps/flats (no snapping!)

### Safety Features

- **3-Second Delay**: Gives you time to focus the game window
- **ESC Emergency Stop**: Press ESC at any time to stop playback immediately
- **Key Release**: Automatically releases all pressed keys on stop

## Troubleshooting

### MIDI File Not Found
- Check the file path is correct
- Use full path or relative path from current directory
- Wrap path in quotes if it contains spaces

### No Notes Playing
- Ensure the game window is focused during the 3-second countdown
- Check that keyboard simulation is not blocked by the game
- Try running as administrator if keys aren't registering

### Wrong Notes Playing
- Verify the key mapping matches your game's piano layout
- Try adjusting the transpose value
- Check if the game uses a different octave arrangement

### Keys Stuck
- The bot should auto-release all keys on stop
- If keys remain stuck, manually press and release them in the game
- Report bug if this happens consistently

## Tips for Best Results

1. **Focus Window**: Make sure the game window is focused before the countdown ends
2. **Test Transpose**: Try different transpose values to find what sounds best
3. **Start Simple**: Test with simple MIDI files first before complex songs
4. **Check Mapping**: Verify the key mapping matches your game's piano layout
5. **Use ESC**: Don't hesitate to use ESC if something goes wrong

## Technical Details

- **MIDI Processing**: Uses `mido` library for accurate MIDI parsing
- **Timing**: Respects MIDI delta times for correct note timing
- **Key Simulation**: Uses `pyautogui.keyDown()` and `keyUp()` for precise control
- **Range**: MIDI notes 48-83 (C3 to B5, 3 full octaves)
- **Keys Supported**: 36 total (21 white keys + 15 black keys, though low octave has partial black key support)

## License

This bot is part of the AutoHeart project. Use responsibly and have fun! 🎹
