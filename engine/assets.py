"""Portable local assets; external weights stay outside the committed source."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
EXTERNAL=ROOT/'data/weights'
RDV_RUNTIME=ROOT/'engine/vendor/rdv'
RDV_WEIGHTS=EXTERNAL/'rendezvous/cholect50_challenge.pth'
CVS_SOURCE=ROOT/'engine/vendor/swincvs'
CVS_WEIGHTS=EXTERNAL/'swincvs/SwinCVS_frozen_ENDP_sd5_bestMAP.pt'
SURGCLIP_DIR=EXTERNAL/'surgclip'
