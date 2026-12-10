#!/usr/bin/env python3
"""Clean fix: find HC-109 end, cut corrupted content, append HC-110 + HC-111."""
import sys

db_path = "/opt/data/projects/Research/CompositionMethods/human_methods_db.md"

with open(db_path, 'r', encoding='utf-8') as f:
    content = f.read()

# The corrupted region starts after HC-109's | ✅ Documented |
# Let's find the LAST occurrence of the end of HC-109 row.
# We know HC-109 ends with: | ✅ Documented |
# After that, there should be | | **HC-110** | ... (leading to truncated content)

# Strategy: find the end of the FULL HC-109 row (not HC-108 which is also on the same line)
# HC-108 and HC-109 are on the SAME line. HC-108 comes first, then HC-109.
# The content from HC-108 to HC-109 includes two | ✅ Documented | markers.

# Let's be more precise: find the boundary after HC-109's last | ✅ Documented |
# and before the corruption starts

# First, check how many HC-108/HC-109 rows there should be
print(f"HC-108 count: {content.count('HC-108')}")
print(f"HC-109 count: {content.count('HC-109')}")

# Find the LAST HC-109 in the file
last_hc109 = content.rfind('HC-109')
print(f"Last HC-109 at byte {last_hc109}")

# Extract from last_hc109 to end  
chunk = content[last_hc109:]
print(f"Chunk length: {len(chunk)}")

# Find the FIRST | ✅ Documented | after the last HC-109 start
doc1 = chunk.find("| ✅ Documented |")
if doc1 < 0:
    print("ERROR: No | ✅ Documented | after HC-109")
    sys.exit(1)

print(f"First | ✅ Documented | at offset {doc1} in chunk")
print(f"Content after: {repr(chunk[doc1:doc1+300])}")

# This first occurrence should be HC-109's ✅ Documented
# After it comes: separator(s) then the start of HC-110
# The boundary we want to cut at is: after HC-109's | ✅ Documented |
cut_pos = last_hc109 + doc1 + len("| ✅ Documented |")
print(f"Cut position: {cut_pos}")

# Content up to cut_pos is good. The rest (from cut_pos onwards) needs to be replaced
good_content = content[:cut_pos]
corrupt_tail = content[cut_pos:]
print(f"Good content length: {len(good_content)}")
print(f"Corrupt tail length: {len(corrupt_tail)}")
print(f"Corrupt tail preview: {repr(corrupt_tail[:200])}")

# Check if this is right - corrupt tail should start with some pipe or separator
# before HC-110

# Now construct the HC-110 row. We need the FULL content.
# The orphaned content from the backup contains the full HC-110 row.
# Let me find it in the corrupt_tail.

# The full HC-110 row should be: 
# | **HC-110** | human (→concrete) | Salsa Dura Arranging — Montuno–Mambo–Moña Sectional Architecture (Clave-Governed Layering × ... × Cierre) | ... | ✅ Documented |

# From corrupt_tail, find the orphaned content that has the parenthetical plus rest
orphan_marker = "(Clave-Governed Layering"
orph_pos = corrupt_tail.find(orphan_marker)
if orph_pos >= 0:
    # The truncated start should be BEFORE orph_pos
    # Find | **HC-110** | in the chunk before orph_pos
    hc110_start = corrupt_tail.find("| **HC-110** |")
    if hc110_start >= 0 and hc110_start < orph_pos:
        # The full row is: from hc110_start to the first | ✅ Documented | after orph_pos
        row_chunk = corrupt_tail[hc110_start:]
        doc_pos = row_chunk.find("| ✅ Documented |")
        if doc_pos >= 0:
            full_hc110 = row_chunk[:doc_pos + len("| ✅ Documented |")]
            print(f"\nFull HC-110 row length: {len(full_hc110)}")
            print(f"  Starts: {full_hc110[:100]}")
            print(f"  Ends: {full_hc110[-100:]}")
        else:
            print("ERROR: Cannot find end of HC-110 row")
            sys.exit(1)
    else:
        print(f"ERROR: HC-110 start at {hc110_start}, orphan at {orph_pos}")
        sys.exit(1)
else:
    # Maybe the orphaned content is in a different form
    print("No orphan marker found. Looking for HC-110 start directly...")
    hc110_start = corrupt_tail.find("| **HC-110** |")
    if hc110_start >= 0:
        row_chunk = corrupt_tail[hc110_start:]
        doc_pos = row_chunk.find("| ✅ Documented |")
        if doc_pos >= 0:
            full_hc110 = row_chunk[:doc_pos + len("| ✅ Documented |")]
            print(f"\nFull HC-110 row length: {len(full_hc110)}")
            print(f"  Starts: {full_hc110[:100]}")
            print(f"  Ends: {full_hc110[-100:]}")
        else:
            print("ERROR: Cannot find end of HC-110 row")
            sys.exit(1)
    else:
        print("ERROR: Cannot find HC-110 at all in corrupt tail")
        sys.exit(1)

# Now also get the HC-111 row
# Find it in the corrupt tail
hc111_start = corrupt_tail.find("| **HC-111** |")
if hc111_start >= 0:
    row111_chunk = corrupt_tail[hc111_start:]
    doc111_pos = row111_chunk.find("| ✅ Documented |")
    if doc111_pos >= 0:
        full_hc111 = row111_chunk[:doc111_pos + len("| ✅ Documented |")]
        print(f"\nHC-111 row length: {len(full_hc111)}")
        print(f"  Starts: {full_hc111[:100]}")
        print(f"  Ends: {full_hc111[-100:]}")
    else:
        print("ERROR: Cannot find end of HC-111 row")
        sys.exit(1)
else:
    print("ERROR: Cannot find HC-111 row")
    sys.exit(1)

# Now construct the new ending
# After good_content (which ends with HC-109's | ✅ Documented |)
# We need: separator + full_hc110 + separator + full_hc111
# The separator between rows is usually a pipe and maybe spaces

# Check what character(s) come after good_content in the original
# What was between HC-109's ✅ Documented and HC-110's start originally?
# From the corrupt tail, look at what's RIGHT after cut_pos
between = corrupt_tail[:50]
print(f"\nCharacters after HC-109 end: {repr(between)}")

# The original format seems to use: | | **HC-NNN** | between rows on the same line
# After HC-NNN's | ✅ Documented | there's usually a | then another | before next row
new_ending = " | " + full_hc110 + " | " + full_hc111

# Write the fixed version
output = good_content + new_ending
with open(db_path, 'w', encoding='utf-8') as f:
    f.write(output)

print(f"\nFixed file written. Size: {len(output)}")
print(f"HC-108 count: {output.count('HC-108')}")
print(f"HC-109 count: {output.count('HC-109')}")
print(f"HC-110 count: {output.count('HC-110')}")
print(f"HC-111 count: {output.count('HC-111')}")

# Show last 300 chars
print(f"\nLast 500 chars: {repr(output[-500:])}")
