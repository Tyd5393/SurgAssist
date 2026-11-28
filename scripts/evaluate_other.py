"""Run and evaluate every clip in the prepared other-procedure demonstration."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.other_demo import main
if __name__=='__main__':main()
