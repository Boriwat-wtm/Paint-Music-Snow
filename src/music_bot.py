#!/usr/bin/env python3
"""
Music Bot - Full Chromatic Scale MIDI Player
Supports 3 octaves with white and black keys
Uses mido for MIDI processing, pyautogui for keyboard simulation
"""

# ============================================================================
# IMPORTS
# ============================================================================

# Standard library imports
import sys
import time
import threading
from collections import Counter

# Third-party imports
import mido
import pyautogui
import keyboard


# ============================================================================
# CONSTANTS - MIDI MAPPINGS
# ============================================================================

# MIDI Note to Keyboard Key Mapping (3 Octaves - Full Chromatic)
# Low Octave: MIDI 48-59 (C3-B3)
# Middle Octave: MIDI 60-71 (C4-B4)  
# High Octave: MIDI 72-83 (C5-B5)

NOTE_TO_KEY = {
    # Low Octave (MIDI 48-59 / C3-B3)
    48: ',',   # C3 (Low C)
    49: 'l',   # C#3
    50: '.',   # D3
    51: ';',   # D#3
    52: '/',   # E3
    53: 'o',   # F3
    54: "'",   # F#3
    55: 'p',   # G3
    56: '[',   # G#3
    57: 'i',   # A3
    58: ']',   # A#3
    59: '\\\\',  # B3
    
    # Middle Octave (MIDI 60-71 / C4-B4)
    60: 'z',   # C4 (Middle C)
    61: 's',   # C#4
    62: 'x',   # D4
    63: 'd',   # D#4
    64: 'c',   # E4
    65: 'v',   # F4
    66: 'g',   # F#4
    67: 'b',   # G4
    68: 'h',   # G#4
    69: 'n',   # A4
    70: 'j',   # A#4
    71: 'm',   # B4
    
    # High Octave (MIDI 72-83 / C5-B5)
    72: 'q',   # C5 (High C)
    73: '2',   # C#5
    74: 'w',   # D5
    75: '3',   # D#5
    76: 'e',   # E5
    77: 'r',   # F5
    78: '5',   # F#5
    79: 't',   # G5
    80: '6',   # G#5
    81: 'y',   # A5
    82: '7',   # A#5
    83: 'u',   # B5
    84: 'i',   # C6 (one note beyond for folding)
}

# Guitar Mode Mapping (Based on game image)
GUITAR_NOTE_TO_KEY = {
    # High Fret (แถวบน)
    72: 'q',   # 1
    73: '2',   # ดำ
    74: 'w',   # 2
    75: '3',   # ดำ
    76: 'e',   # 3
    77: 'r',   # 4
    78: '5',   # ดำ
    79: 't',   # 5
    80: '6',   # ดำ
    81: 'y',   # 6
    82: '7',   # ดำ
    83: 'u',   # 7
    84: 'i',   # 1 (octave)
    
    # Mid Fret (แถวกลาง)
    60: 'a',   # 1
    61: 's',   # 2
    62: 'd',   # 3
    63: 'f',   # 4
    64: 'g',   # 5
    65: 'h',   # 6
    66: 'j',   # 7
}


# ============================================================================
# CONSTANTS - SETTINGS
# ============================================================================

# Range boundaries
MIN_NOTE = 48  # C3 (Low C)
MAX_NOTE = 83  # B5 (High B)

# Instrument Mode
INSTRUMENT_MODE = "piano"  # Options: "piano", "guitar"

# Note handling mode
NOTE_HANDLING_MODE = "clamp"  # Options: "skip", "fold", "clamp"
# "skip" = ไม่เล่นโน้ตที่ไม่มี mapping (เสียหาย)
# "fold" = พับโน้ตกลับเข้า range ด้วย octave (เสียงเพี้ยนมาก)
# "clamp" = จำกัดให้อยู่ในช่วง เลือกโน้ตใกล้เคียงที่สุด (แนะนำ - เสียงไม่เพี้ยน)


# ============================================================================
# UTILITY FUNCTIONS - NOTE HANDLING
# ============================================================================

def fold_note_to_range(note):
    """
    Fold notes outside the 3-octave range into the playable range
    Only folds notes that are strictly outside MIN_NOTE to MAX_NOTE
    """
    # If note is in range, return as-is
    if MIN_NOTE <= note <= MAX_NOTE:
        return note
    
    # Fold notes that are too low
    while note < MIN_NOTE:
        note += 12  # Move up one octave
    
    # Fold notes that are too high
    while note > MAX_NOTE:
        note -= 12  # Move down one octave
    
    return note


def clamp_note_to_range(note):
    """
    Clamp notes to the nearest playable note in range
    This prevents sound distortion by playing the closest available note
    """
    # If note is in range, return as-is
    if MIN_NOTE <= note <= MAX_NOTE:
        return note
    
    # If too low, use the lowest note
    if note < MIN_NOTE:
        return MIN_NOTE
    
    # If too high, use the highest note
    if note > MAX_NOTE:
        return MAX_NOTE
    
    return note


def get_keyboard_key(midi_note):
    """
    Convert MIDI note to keyboard key
    Returns the keyboard key to press, or None if unmapped
    """
    # Select the appropriate note mapping based on instrument mode
    note_map = GUITAR_NOTE_TO_KEY if INSTRUMENT_MODE == "guitar" else NOTE_TO_KEY
    
    # Apply note handling based on mode
    if NOTE_HANDLING_MODE == "fold":
        # Fold the note into playable range by octaves
        adjusted_note = fold_note_to_range(midi_note)
        return note_map.get(adjusted_note)
    elif NOTE_HANDLING_MODE == "clamp":
        # Clamp to nearest note in range (recommended - no distortion)
        adjusted_note = clamp_note_to_range(midi_note)
        return note_map.get(adjusted_note)
    else:
        # Skip mode: Only play if note exists in mapping
        return note_map.get(midi_note)


def format_time(seconds):
    """Format seconds to MM:SS"""
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{mins:02d}:{secs:02d}"


# ============================================================================
# ANALYSIS FUNCTIONS
# ============================================================================

def analyze_midi_file(midi_file_path):
    """
    Analyze MIDI file to determine note range and suggest optimal transpose
    Returns: (min_note, max_note, suggested_transpose, note_distribution)
    """
    print(f"\n🎵 Analyzing MIDI file: {midi_file_path}")
    
    try:
        mid = mido.MidiFile(midi_file_path)
    except Exception as e:
        print(f"❌ Error loading MIDI file: {e}")
        sys.exit(1)
    
    notes = []
    
    # Collect all note_on events
    for track in mid.tracks:
        for msg in track:
            if msg.type == 'note_on' and msg.velocity > 0:
                notes.append(msg.note)
    
    if not notes:
        print("⚠️  No notes found in MIDI file!")
        return None, None, 0, {}
    
    min_note = min(notes)
    max_note = max(notes)
    note_range = max_note - min_note
    
    print(f"📊 Note range: {min_note} to {max_note} (span: {note_range} semitones)")
    print(f"📊 Playable range: {MIN_NOTE} to {MAX_NOTE} (span: {MAX_NOTE - MIN_NOTE} semitones)")
    
    # Calculate optimal transpose
    # Try to center the notes in the playable range
    current_center = (min_note + max_note) / 2
    target_center = (MIN_NOTE + MAX_NOTE) / 2
    suggested_transpose = int(round(target_center - current_center))
    
    # Adjust by octaves if needed to fit most notes
    while suggested_transpose > 6:
        suggested_transpose -= 12
    while suggested_transpose < -6:
        suggested_transpose += 12
    
    # Test how many notes would be in range with this transpose
    transposed_min = min_note + suggested_transpose
    transposed_max = max_note + suggested_transpose
    
    notes_in_range = sum(1 for n in notes if MIN_NOTE <= n + suggested_transpose <= MAX_NOTE)
    percent_in_range = (notes_in_range / len(notes)) * 100
    
    # Also calculate for 0 transpose (no transposition)
    notes_in_range_zero = sum(1 for n in notes if MIN_NOTE <= n <= MAX_NOTE)
    percent_in_range_zero = (notes_in_range_zero / len(notes)) * 100
    notes_to_fold_zero = len(notes) - notes_in_range_zero
    
    print(f"\n💡 Suggested transpose: {suggested_transpose:+d} semitones")
    print(f"   Transposed range: {transposed_min} to {transposed_max}")
    print(f"   Notes in playable range: {notes_in_range}/{len(notes)} ({percent_in_range:.1f}%)")
    
    print(f"\n🎵 No transpose (0):")
    print(f"   Notes directly playable: {notes_in_range_zero}/{len(notes)} ({percent_in_range_zero:.1f}%)")
    print(f"   Notes that will be folded: {notes_to_fold_zero} ({(notes_to_fold_zero/len(notes)*100):.1f}%)")
    
    # Count note distribution
    note_counter = Counter(notes)
    
    return min_note, max_note, suggested_transpose, note_counter


# ============================================================================
# PLAYBACK PREPARATION
# ============================================================================

def play_key_thread(key, duration=0.03):
    """Function to press key in a separate thread using keyboard library"""
    try:
        keyboard.press(key)
        time.sleep(duration)
        keyboard.release(key)
    except:
        pass


def build_absolute_time_messages(midi_file):
    """
    Build list of messages with absolute time for seeking support
    Returns: list of (absolute_time, message) tuples and total duration
    
    Note: mido automatically converts MIDI delta times to seconds based on tempo
    """
    messages = []
    current_time = 0.0
    
    # Merge all tracks into single timeline
    for msg in midi_file:
        current_time += msg.time
        if msg.type in ['note_on', 'note_off']:
            messages.append((current_time, msg))
    
    total_duration = current_time if messages else 0
    return messages, total_duration


# ============================================================================
# MAIN PLAYBACK FUNCTION
# ============================================================================

def play_midi_file(midi_file_path, transpose=0):
    """
    Play MIDI file using keyboard simulation with threading for better timing
    Supports seeking with Left/Right arrow keys
    """
    print(f"\n🎹 Loading MIDI file with transpose: {transpose:+d}")
    print(f"🎸 Instrument mode: {INSTRUMENT_MODE.upper()}")
    print(f"🎯 Note handling mode: {NOTE_HANDLING_MODE.upper()}")
    if NOTE_HANDLING_MODE == "skip":
        print(f"   (Notes outside range will be skipped)")
    elif NOTE_HANDLING_MODE == "clamp":
        print(f"   (Notes outside range will use nearest playable note - no distortion)")
    else:
        print(f"   (Notes outside range will be folded to nearest octave)")
    
    try:
        mid = mido.MidiFile(midi_file_path)
    except Exception as e:
        print(f"❌ Error loading MIDI file: {e}")
        return
    
    # Build message list with absolute time for seeking
    print(f"🔄 Processing MIDI file...")
    messages, total_duration = build_absolute_time_messages(mid)
    
    if not messages:
        print("⚠️  No playable messages found!")
        return
    
    print(f"⏱️  Total duration: {format_time(total_duration)}")
    print(f"⏱️  Starting in 3 seconds...")
    print(f"")
    print(f"🎮 Controls:")
    print(f"   ← → : Skip ±5 seconds")
    print(f"   ESC : Stop")
    time.sleep(3)
    
    print("\n🎵 Playing!\n")
    
    # Disable pyautogui pause for speed
    original_pause = pyautogui.PAUSE
    pyautogui.PAUSE = 0
    
    notes_played = 0
    notes_skipped = 0
    current_position = 0
    playback_start_time = time.time()
    seek_offset = 0.0  # Accumulated seek offset
    last_display_time = 0
    active_keys = set()  # Track currently held keys
    
    try:
        while current_position < len(messages):
            # Check for seek commands
            if keyboard.is_pressed('right'):
                seek_offset += 5.0
                playback_start_time = time.time()
                print(f"\n⏩ Skip +5s → {format_time(seek_offset)}")
                time.sleep(0.2)  # Debounce
                continue
            
            if keyboard.is_pressed('left'):
                seek_offset = max(0, seek_offset - 5.0)
                playback_start_time = time.time()
                # Reset position to beginning and fast-forward to new position
                current_position = 0
                print(f"\n⏪ Skip -5s → {format_time(seek_offset)}")
                time.sleep(0.2)  # Debounce
                continue
            
            # Check Emergency Stop
            if keyboard.is_pressed('esc'):
                print("\n⛔ Emergency stop!")
                break
            
            # Get current playback time
            elapsed_since_start = time.time() - playback_start_time
            current_time = seek_offset + elapsed_since_start
            
            # Display progress every 2 seconds
            if current_time - last_display_time >= 2.0:
                progress = (current_time / total_duration * 100) if total_duration > 0 else 0
                progress_bar = "█" * int(progress / 5) + "░" * (20 - int(progress / 5))
                print(f"\r⏱️  {format_time(current_time)} / {format_time(total_duration)} [{progress_bar}] {progress:.1f}%", end='', flush=True)
                last_display_time = current_time
            
            # Play all messages that should have been played by now
            while current_position < len(messages):
                msg_time, msg = messages[current_position]
                
                if msg_time > current_time:
                    # Calculate exact sleep time until next message
                    sleep_time = msg_time - current_time
                    if sleep_time > 0.001:  # Only sleep if significant time remains
                        time.sleep(min(sleep_time * 0.9, 0.05))  # Sleep 90% of remaining time, max 50ms
                    break
                
                # Handle note_on - PRESS and HOLD key
                if msg.type == 'note_on' and msg.velocity > 0:
                    transposed_note = msg.note + transpose
                    key = get_keyboard_key(transposed_note)
                    
                    if key:
                        try:
                            keyboard.press(key)
                            active_keys.add(key)
                            notes_played += 1
                        except Exception as e:
                            pass
                    else:
                        notes_skipped += 1
                
                # Handle note_off - RELEASE key
                elif msg.type == 'note_off' or (msg.type == 'note_on' and msg.velocity == 0):
                    transposed_note = msg.note + transpose
                    key = get_keyboard_key(transposed_note)
                    
                    if key and key in active_keys:
                        try:
                            keyboard.release(key)
                            active_keys.discard(key)
                        except Exception as e:
                            pass
                
                current_position += 1
            
            # Small sleep to prevent busy waiting (only if no smarter sleep above)
            if current_position >= len(messages) or messages[current_position][0] - current_time <= 0.001:
                time.sleep(0.001)
            
    except KeyboardInterrupt:
        print("\n⛔ Interrupted!")
    except Exception as e:
        print(f"\nError: {e}")
    finally:
        # Restore original pause setting
        pyautogui.PAUSE = original_pause
        
    # Clear any stuck keys just in case
    print(f"\n\n📤 Releasing {len(active_keys)} active keys...")
    for key in active_keys:
        try: 
            keyboard.release(key)
        except: 
            pass
    
    # Also clear all mapped keys as safety
    for k in NOTE_TO_KEY.values():
        try: keyboard.release(k)
        except: pass
    
    # Also clear guitar keys
    for k in GUITAR_NOTE_TO_KEY.values():
        try: keyboard.release(k)
        except: pass
    
    # Final progress display
    print(f"\r⏱️  {format_time(total_duration)} / {format_time(total_duration)} [████████████████████] 100.0%")
            
    print(f"\n✅ Playback complete!")
    print(f"   Notes played: {notes_played}")
    print(f"   Notes skipped: {notes_skipped}")
    if notes_skipped > 0:
        print(f"   💡 Tip: Try transpose or enable 'fold' mode to play more notes")


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """Main entry point"""
    print("=" * 60)
    print("🎹 MUSIC BOT - Full Chromatic Scale (3 Octaves)")
    print("=" * 60)
    
    # Get MIDI file path from command line or prompt
    if len(sys.argv) > 1:
        midi_file = sys.argv[1]
    else:
        midi_file = input("\n📂 Enter MIDI file path: ").strip().strip('"')
    
    # Analyze the MIDI file
    min_note, max_note, suggested_transpose, note_dist = analyze_midi_file(midi_file)
    
    if min_note is None:
        return
    
    # Ask for instrument mode
    print(f"\n🎸 Select Instrument Mode:")
    print(f"   1 = Piano (3 octaves, all keys)")
    print(f"   2 = Guitar (2 frets: Q-W-E-R-T-Y-U / A-S-D-F-G-H-J)")
    mode_choice = input("\n   Enter mode [default: 1 Piano]: ").strip()
    
    global INSTRUMENT_MODE
    if mode_choice == '2':
        INSTRUMENT_MODE = "guitar"
        print("   ✅ Guitar mode selected")
    else:
        INSTRUMENT_MODE = "piano"
        print("   ✅ Piano mode selected")
    
    # Ask user if they want to use suggested transpose
    print(f"\n❓ Transpose options:")
    print(f"   0 = No transpose (keep original pitch, fold out-of-range notes)")
    print(f"   {suggested_transpose:+d} = Suggested (fit more notes directly)")
    print(f"   Or enter any custom value")
    user_choice = input("\n   Enter transpose value [default: 0]: ").strip().lower()
    
    if user_choice in ['', 'n', 'no']:
        transpose = 0
    elif user_choice in ['y', 'yes']:
        transpose = suggested_transpose
    else:
        try:
            transpose = int(user_choice)
        except ValueError:
            print("⚠️  Invalid input, using 0 transpose")
            transpose = 0
    
    # Play the MIDI file
    play_midi_file(midi_file, transpose)
    
    print("\n" + "=" * 60)
    print("👋 Music Bot stopped. Goodbye!")
    print("=" * 60)


# ============================================================================
# SCRIPT EXECUTION
# ============================================================================

if __name__ == "__main__":
    main()
