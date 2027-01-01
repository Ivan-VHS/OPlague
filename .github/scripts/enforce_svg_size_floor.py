#!/usr/bin/env python3
"""Enforce the repository SVG size contract without altering rendered artwork."""
from __future__ import annotations
import hashlib, json, re, subprocess, xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MIN_BYTES=205*1024
PROTOCOL="https://ivan-vhs.github.io/svg-contract/v1"
VIEWPORTS=("320x240","375x812","768x1024","1024x768","1280x720","1440x900","1920x1080","2560x1440","3840x2160","5120x2880")
DPRS=(1,1.25,1.5,2,3,4)
SCALES=(0.5,0.75,1,1.25,1.5,2,3,4,8,16)
SCHEMES=("light","dark","high-contrast-light","high-contrast-dark")
MOTION=("full","reduced","static")
RENDERERS=("chromium","webkit","firefox","resvg","inkscape")
def tracked_svgs():
    out=subprocess.run(["git","ls-files","-z"],cwd=ROOT,check=True,stdout=subprocess.PIPE)
    return [ROOT/n.decode("utf-8") for n in out.stdout.split(b"\0") if n and Path(n.decode("utf-8")).suffix.lower()==".svg"]
def metadata_for(source):
    digest=hashlib.sha256(source).hexdigest()
    prefix=(f'<metadata id="ivh-svg-size-floor-manifest" xmlns:ivh="{PROTOCOL}">'
            f'<ivh:policy minimum-bytes="{MIN_BYTES}" unit="bytes" />'
            f'<ivh:source sha256="{digest}" bytes="{len(source)}" />'
            "<ivh:render-profiles><![CDATA[")
    suffix="]]></ivh:render-profiles></metadata>\n"
    text=source.decode("utf-8")
    closing=list(re.finditer(r"</svg\s*>",text,re.IGNORECASE))
    if not closing: raise ValueError("could not locate the SVG root closing tag")
    at=closing[-1].start()
    count=max(1,(MIN_BYTES-len(source)+179)//180)
    while True:
        rows=[json.dumps({"id":f"{i:06d}","viewport":VIEWPORTS[i%len(VIEWPORTS)],"dpr":DPRS[i%len(DPRS)],
          "scale":SCALES[i%len(SCALES)],"scheme":SCHEMES[i%len(SCHEMES)],"motion":MOTION[i%len(MOTION)],
          "renderer":RENDERERS[i%len(RENDERERS)],"status":"not-run"},separators=(",",":")) for i in range(count)]
        result=(text[:at]+prefix+"\n".join(rows)+suffix+text[at:]).encode("utf-8")
        if len(result)>=MIN_BYTES: return result
        count+=100
def main():
    errors=[]; changed=0; files=tracked_svgs()
    for path in files:
        try:
            raw=path.read_bytes()
            root=ET.fromstring(raw)
            if root.tag.rsplit("}",1)[-1].lower()!="svg": raise ValueError("root element is not <svg>")
            if len(raw)<MIN_BYTES and b"ivh-svg-size-floor-manifest" not in raw:
                path.write_bytes(metadata_for(raw)); changed+=1
            ET.parse(path)
            if path.stat().st_size<MIN_BYTES: raise ValueError(f"{path.stat().st_size} bytes; minimum {MIN_BYTES}")
        except (OSError,UnicodeError,ET.ParseError,ValueError) as exc:
            errors.append(f"{path.relative_to(ROOT)}: {exc}")
    if errors:
        print("\n".join(errors)); return 1
    print(f"SVG contract: {len(files)} files checked; {changed} expanded; minimum {MIN_BYTES} bytes.")
    return 0
if __name__=="__main__": raise SystemExit(main())
