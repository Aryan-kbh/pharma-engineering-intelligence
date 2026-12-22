"""Run from the repository root without installing the project as a package."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/"src"))
from pei.pipeline import main
if __name__=="__main__":
    main()
