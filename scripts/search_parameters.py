"""
Epeditor Skill - Search Parameters Script
Helps users find specific classes, objects, or fields in an IDF file
using keywords.
"""
import epeditor as ed
import sys
import os

def search_idf(idf_path, keyword, search_type='anything'):
    if not os.path.exists(idf_path):
        print(f"Error: File not found {idf_path}")
        return

    # Initialize model
    model = ed.IDFModel(idf_path)
    
    # Map search type string to ed.utils constants
    type_map = {
        'anything': ed.utils.ANYTHING,
        'class': ed.utils.CLASS,
        'object': ed.utils.OBJECT,
        'field': ed.utils.FIELD
    }
    stype = type_map.get(search_type.lower(), ed.utils.ANYTHING)
    
    print(f"\nSearching for '{keyword}' (Type: {search_type}) in {os.path.basename(idf_path)}...")
    print("-" * 60)
    
    # Perform search (non-strict for keyword matching)
    results = model.search(keyword, strict=False, searchtype=stype)
    
    if not results:
        print("No matches found.")
        return

    print(f"Found {len(results)} matches:")
    for i, res in enumerate(results):
        # res is an IDFsearchresult object
        out = f"[{i+1}] Class: {res.idfclass} | Object: {res.name}"
        if res.field:
            out += f" | Field: {res.field}"
        print(out)
    print("-" * 60)
    print("Tip: Use 'ed.IDFEditor.eval(model, \"Class>Name>Field\")' with these values in your script.")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 search_parameters.py <idf_path> <keyword> [type: anything|class|object|field]")
        sys.exit(1)
    
    path = sys.argv[1]
    key = sys.argv[2]
    t = sys.argv[3] if len(sys.argv) > 3 else 'anything'
    
    search_idf(path, key, t)
