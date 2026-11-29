"""Inspect the actual Stanford archive and make a reproducible video-disjoint split."""
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import random
import shutil
import xml.etree.ElementTree as ET
import zipfile

from PIL import Image
import yaml

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/m2cai16_tool_locations"
ARCHIVE=BASE/"m2cai16-tool-locations.zip"
NAMES=["Grasper","Bipolar","Hook","Scissors","Clipper","Irrigator","SpecimenBag"]


def main():
    output=BASE/"yolo"
    if (output/"split.json").exists():
        raise FileExistsError("Split already frozen; preserving it")
    records=[]
    coordinate_corrections=[]
    by_video=defaultdict(Counter)
    with zipfile.ZipFile(ARCHIVE) as archive:
        prefix="m2cai16-tool-locations/"
        xmls=sorted(n for n in archive.namelist() if n.startswith(prefix+"Annotations/") and n.endswith(".xml"))
        original_jpgs=[n for n in archive.namelist() if n.startswith(prefix+"JPEGImages/") and n.endswith(".jpg") and "_flip" not in n]
        archived_flips=[n for n in archive.namelist() if n.startswith(prefix+"JPEGImages/") and n.endswith(".jpg") and "_flip" in n]
        for relative in ["README","class_list.txt","ImageSets/Main/train.txt","ImageSets/Main/val.txt","ImageSets/Main/test.txt"]:
            target=BASE/"raw"/relative
            target.parent.mkdir(parents=True,exist_ok=True)
            payload=archive.read(prefix+relative)
            if target.exists():
                assert target.read_bytes()==payload,"preserving divergent existing raw file"
            else:
                target.write_bytes(payload)
        for name in xmls:
            tree=ET.fromstring(archive.read(name))
            stem=Path(name).stem
            video=stem.split("_")[0]
            frame=int(stem.split("_")[1])
            width,height=int(tree.findtext("size/width")),int(tree.findtext("size/height"))
            boxes=[]
            for obj in tree.findall("object"):
                label=obj.findtext("name")
                assert label in NAMES,label
                b=obj.find("bndbox")
                xmin,ymin,xmax,ymax=[float(b.findtext(k)) for k in ("xmin","ymin","xmax","ymax")]
                # VOC2007 is1-indexed/inclusive; convert to zero-indexed half-open coordinates.
                x1,y1,x2,y2=xmin-1,ymin-1,xmax,ymax
                raw=[x1,y1,x2,y2]
                x1,y1,x2,y2=max(0,x1),max(0,y1),min(width,x2),min(height,y2)
                if raw!=[x1,y1,x2,y2]:
                    coordinate_corrections.append({"id":stem,"class":label,"voc_raw":[xmin,ymin,xmax,ymax],
                                                   "converted_clipped":[x1,y1,x2,y2],"image_size":[width,height]})
                assert 0<=x1<x2<=width and 0<=y1<y2<=height,(name,boxes)
                boxes.append({"class_id":NAMES.index(label),"name":label,"xyxy":[x1,y1,x2,y2],
                              "difficult":int(obj.findtext("difficult","0"))})
                by_video[video][label]+=1
            image_name=prefix+"JPEGImages/"+stem+".jpg"
            assert image_name in original_jpgs
            image_path=BASE/"raw/JPEGImages"/(stem+".jpg")
            image_path.parent.mkdir(parents=True,exist_ok=True)
            payload=archive.read(image_name)
            if image_path.exists():
                assert image_path.read_bytes()==payload,"preserving divergent existing source image"
            else:
                image_path.write_bytes(payload)
            xml_path=BASE/"raw/Annotations"/(stem+".xml")
            xml_path.parent.mkdir(parents=True,exist_ok=True)
            payload=archive.read(name)
            if xml_path.exists():
                assert xml_path.read_bytes()==payload
            else:
                xml_path.write_bytes(payload)
            with Image.open(image_path) as image:
                assert image.size==(width,height),(stem,image.size,(width,height))
            records.append({"id":stem,"video":video,"frame":frame,"width":width,"height":height,
                            "image":str(image_path),"annotation":str(xml_path),"boxes":boxes})
    videos=sorted(by_video)
    assert len(videos)==10
    rng=random.Random(42)
    # Predeclared annotation-only constraint: every split must contain all seven classes.
    # No model output, target-case performance or clinical switch frame is consulted.
    split=None
    for attempt in range(10000):
        ordering=videos.copy();rng.shuffle(ordering)
        proposed={"train":sorted(ordering[:7]),"val":sorted(ordering[7:9]),"test":sorted(ordering[9:])}
        counts={part:sum((by_video[v] for v in ids),Counter()) for part,ids in proposed.items()}
        if all(all(counts[part][label]>0 for label in NAMES) for part in proposed):
            split=proposed
            break
    if split is None:
        raise RuntimeError("No video-disjoint7/2/1 split with all classes in each split; raw data preserved")
    assignments={video:part for part,ids in split.items() for video in ids}
    assert len(assignments)==10
    output.mkdir(parents=True,exist_ok=True)
    image_counts=Counter()
    class_counts={part:Counter() for part in split}
    lines={part:[] for part in split}
    for record in records:
        part=assignments[record["video"]]
        record["split"]=part
        images=output/"images"/part
        labels=output/"labels"/part
        images.mkdir(parents=True,exist_ok=True);labels.mkdir(parents=True,exist_ok=True)
        target=images/(record["id"]+".jpg")
        shutil.copy2(record["image"],target)
        yolo=[]
        for box in record["boxes"]:
            x1,y1,x2,y2=box["xyxy"]
            normalized=[(x1+x2)/2/record["width"],(y1+y2)/2/record["height"],(x2-x1)/record["width"],(y2-y1)/record["height"]]
            assert all(0<=v<=1 for v in normalized)
            yolo.append(str(box["class_id"])+" "+" ".join(f"{v:.9f}" for v in normalized))
            class_counts[part][box["name"]]+=1
        (labels/(record["id"]+".txt")).write_text("\n".join(yolo)+"\n")
        image_counts[part]+=1
        lines[part].append(str(target))
    for part,values in lines.items():
        (output/(part+".txt")).write_text("\n".join(values)+"\n")
    config={"path":str(output),"train":"train.txt","val":"val.txt","test":"test.txt","names":dict(enumerate(NAMES))}
    (output/"dataset.yaml").write_text(yaml.safe_dump(config,sort_keys=False))
    with ARCHIVE.open("rb") as stream:
        sha=hashlib.file_digest(stream,"sha256").hexdigest()
    result={"seed":42,"videos":split,"sampling_attempt":attempt+1,"split_policy":"7train/2val/1test videos; first seeded shuffle with all7 annotation classes in every split",
            "split_frozen_before_training":True,"no_frame_video_leakage":True,"images_per_split":dict(image_counts),
            "boxes_per_class_per_split":{part:dict(counts) for part,counts in class_counts.items()},
            "boxes_per_class_per_video":{video:dict(counts) for video,counts in by_video.items()},
            "url":"https://ai.stanford.edu/~syyeung/resources/m2cai16-tool-locations.zip",
            "archive_bytes":ARCHIVE.stat().st_size,"archive_sha256":sha,"annotation_format":"PASCAL VOC2007 XML;1-indexed inclusive bbox ->0-index half-open -> normalizedYOLO",
            "actual_xml_frames":len(records),"actual_original_jpegs":len(original_jpgs),"actual_boxes":sum(len(r["boxes"]) for r in records),
            "published_frames":2532,"published_boxes":3141,"published_count_discrepancy":"Current official ZIP has2811XML frames/3929boxes, differs from website2532/3141; actual archive used without inventing missing exclusions",
            "ignored_archived_flipped_jpegs":len(archived_flips),"flip_policy":"No XML annotation for archived _flip.jpg; exclude rather than label as background; all flips retained in original archive",
            "original_ImageSets_policy":"Preserved as raw evidence, not used because they mix frames across video splits",
            "coordinate_policy":"VOC1-indexed/inclusive conversion then deterministic image-bound clipping for source annotation defects; no box dropped",
            "coordinate_corrections":coordinate_corrections,"coordinate_correction_count":len(coordinate_corrections),
            "record_manifest":str(output/"records.json"),"dataset_yaml":str(output/"dataset.yaml")}
    (output/"records.json").write_text(json.dumps(records,indent=2)+"\n")
    (output/"split.json").write_text(json.dumps(result,indent=2)+"\n")
    (ROOT/"results/task5_data_manifest.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2),flush=True)


if __name__=="__main__":
    main()
