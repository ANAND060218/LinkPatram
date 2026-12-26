"""Render a narrated evidence walkthrough from the archived results.

Requires Pillow, PyMuPDF, ffmpeg and Windows System.Speech. The video is a
recorded evidence presentation, not a capture of live model inference.
"""
import json
import os
import subprocess
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import pymupdf

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'dist/walkthrough'
W,H=1280,720
INK='#243c30';MUTED='#536659';GREEN='#28563f';PAPER='#f4f3ec';ACC='#a65332'


def font(size,serif=False):
    path=Path('C:/Windows/Fonts')/('georgia.ttf' if serif else 'segoeui.ttf')
    return ImageFont.truetype(str(path),size)


def wrap(draw,s,f,width):
    lines=[];line=''
    for word in s.split():
        cand=(line+' '+word).strip()
        if line and draw.textlength(cand,font=f)>width:lines.append(line);line=word
        else:line=cand
    if line:lines.append(line)
    return lines


def page_image(doc,page):
    with pymupdf.open(ROOT/'data/bharatcrossref_v2/pdfs'/doc) as d:
        p=d[page-1].get_pixmap(dpi=100,colorspace=pymupdf.csRGB)
        return Image.frombytes('RGB',(p.width,p.height),p.samples)


def make():
    OUT.mkdir(parents=True,exist_ok=True)
    rows=json.loads((ROOT/'results/v3/bharatcrossref_patram/answers.json').read_text(encoding='utf-8'))
    lookup={(r['id'],r['system']):r for r in rows}
    r1=lookup['BCR-XR-07-en','hybrid_structural'];base=lookup['BCR-XR-07-en','hybrid_flat']
    tamil=lookup['BCR-XR-04-ta','hybrid_structural']
    slides=[
      ('LinkPatram','Reference-aware document retrieval for Bharat',[],
       'LinkPatram helps researchers inspect answers across long public documents. A policy paragraph can refer to a table many pages away. Retrieving the paragraph alone leaves the answer without its context.'),
      ('Follow the reference','RBI · physical pages 7 and 12',r1['retrieved'],
       f"For this RBI question, the hybrid baseline selected pages {', '.join(str(p[1]) for p in base['retrieved'])}. Its recorded status was {base['status']}. The reference graph selected pages {', '.join(str(p[1]) for p in r1['retrieved'])}. Patram answered {r1['answer']}. The source pages are shown here."),
      ('Across languages','Tamil query · Budget annexure',tamil['retrieved'],
       f"The same approach supports Tamil questions over English documents. In this recorded example the selected pages are {', '.join(str(p[1]) for p in tamil['retrieved'])}. The answer is {tamil['answer']}. The document reference connects the question context to the annexure."),
      ('Measured on public documents','BharatCrossRef-v2 · 52 answerable questions',[],
       'At a fixed budget of two pages, the hybrid baseline retrieved all required evidence for 30 of 52 answerable questions. Adding the graph reached 33 of 52. Adaptive retrieval reached 36 of 52. The graph gain has uncertainty and the development and test splits share six pages.'),
      ('Unseen document test','ISRO · 12 answerable questions',[],
       'On two unseen ISRO brochures, rasterized to remove the text layer, Patram with hybrid graph retrieval answered 11 of 12 questions exactly. Tesseract matched retrieval on this small set. One arithmetic answer was wrong despite retrieving both pages. These are synthetic raster copies, and the test has no explicit reference jumps.'),
      ('Inspect and reproduce','Public code · local evidence studio',[],
       'The public repository contains the saved predictions, evaluation scripts, and a local evidence studio. Run Python ui app dot py to open the studio. The upload view uses CPU text analysis. The Kaggle notebook runs the GPU pipeline. LinkPatram keeps source pages visible so readers can check the evidence.')]
    narration=[]
    for i,(title,subtitle,pages,voice) in enumerate(slides):
        im=Image.new('RGB',(W,H),PAPER);d=ImageDraw.Draw(im)
        d.rectangle((0,0,W,54),fill=GREEN);d.text((36,13),'LINKPATRAM  /  EVIDENCE WALKTHROUGH',font=font(20),fill='white')
        d.text((42,80),title,font=font(46,True),fill=INK);d.text((44,143),subtitle,font=font(22),fill=MUTED)
        if pages:
            for j,(doc,page) in enumerate(pages[:2]):
                pic=page_image(doc,page);pic.thumbnail((520,470))
                x=90+j*600+(520-pic.width)//2;y=190+(470-pic.height)//2
                im.paste(pic,(x,y));d.text((95+j*600,665),f'{doc}  ·  p{page}',font=font(16),fill=GREEN)
        else:
            d.rounded_rectangle((44,205,1236,630),radius=12,fill='#e4ebdf')
            y=240
            for line in wrap(d,voice,font(28),1090):
                d.text((76,y),line,font=font(28),fill=INK);y+=40
        d.text((1160,20),f'{i+1:02}/{len(slides):02}',font=font(16),fill='white')
        im.save(OUT/f'slide{i}.png')
        (OUT/f'voice{i}.txt').write_text(voice,encoding='utf-8')
        speech='''Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$synth.Rate = -1
$synth.SetOutputToWaveFile($env:LINKPATRAM_SPEECH_OUTPUT)
$synth.Speak([System.IO.File]::ReadAllText($env:LINKPATRAM_SPEECH_INPUT))
$synth.Dispose()'''
        subprocess.run(['powershell','-NoProfile','-Command',speech],check=True,
            env={**os.environ,'LINKPATRAM_SPEECH_INPUT':str(OUT/f'voice{i}.txt'),
                 'LINKPATRAM_SPEECH_OUTPUT':str(OUT/f'voice{i}.wav')})
        with wave.open(str(OUT/f'voice{i}.wav')) as wav:
            params=wav.getparams();data=wav.readframes(wav.getnframes());duration=wav.getnframes()/wav.getframerate()
        narration.append((params,data,duration+1.2))
    params=narration[0][0]
    with wave.open(str(OUT/'narration.wav'),'wb') as out:
        out.setparams(params)
        for p,data,duration in narration:
            if (p.nchannels,p.sampwidth,p.framerate)!=(params.nchannels,params.sampwidth,params.framerate):raise ValueError('Inconsistent speech format')
            out.writeframes(data);out.writeframes(b'\0'*(int(1.2*params.framerate)*params.nchannels*params.sampwidth))
    listing=[]
    for i,(_,_,duration) in enumerate(narration):
        listing.extend([f"file '{(OUT/f'slide{i}.png').as_posix()}'",f'duration {duration:.3f}'])
    listing.append(f"file '{(OUT/f'slide{len(slides)-1}.png').as_posix()}'")
    (OUT/'slides.txt').write_text('\n'.join(listing),encoding='utf-8')
    target=ROOT/'dist/LinkPatram_Demo_Walkthrough.mp4'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',str(OUT/'slides.txt'),
        '-i',str(OUT/'narration.wav'),'-vf','fps=25,format=yuv420p','-c:v','libx264','-preset','fast',
        '-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',str(target)],check=True)
    print(target)


if __name__=='__main__':make()
