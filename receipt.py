import asyncio
from PIL import Image,ImageOps
from winrt.windows.media.ocr import OcrEngine
from winrt.windows.graphics.imaging import SoftwareBitmap,BitmapPixelFormat
from winrt.windows.storage.streams import DataWriter
from winrt.windows.globalization import Language
import winrt.windows.foundation.collections
async def read(im):
    e=OcrEngine.try_create_from_user_profile_languages()
    b=SoftwareBitmap(BitmapPixelFormat.BGRA8,*im.size)
    w=DataWriter();w.write_bytes(im.convert('RGBA').tobytes());b.copy_from_buffer(w.detach_buffer())
    return (await e.recognize_async(b)).text
import re
digits={tuple(mask):str(n) for n,mask in enumerate([
[254,257,257,257,257,254],[258,258,511,256,256],[386,321,289,289,273,270],
[130,257,273,273,273,238],[48,40,36,34,511,32],[143,265,265,265,265,241],
[252,266,265,265,265,240],[1,257,193,49,13,3],[238,273,273,273,273,238],[30,289,289,289,161,126]])}
digits[(384,)]=','
def number(im,box):
    a=im.crop(box).convert('L')
    groups=[];prev=False
    for i in range(a.width):
        n=sum(1<<j for j in range(9) if a.getpixel((i,j))>150)
        if n:
            if not prev:groups.append([])
            groups[-1].append(n)
        prev=n
    text=''.join(digits.get(tuple(g),'?') for g in groups)
    if not re.fullmatch(r'[1-9][0-9]*(?:,[0-9]{3})*',text):raise ValueError('Unclear digits')
    return int(text.replace(',',''))
def locate(im):
    raw=im.convert('L').point([0]*245+[1]*11).tobytes()
    k=raw.find(bytes(map(int,'1010000000001010000100100000000000101100010100001010000101000101000001100010010100001010001010001010000101100010')))
    if k<0:return
    y,x=divmod(k,im.width)
    return im.crop((x-118,y-21,x+230,y+267))
def decode(a):
    def ocr(box):
        v=ImageOps.invert(a.crop(box).convert('L'))
        return asyncio.run(read(v.resize((v.width*3,v.height*3)))).strip()
    if ocr((104,8,245,35)).casefold()!='kauf abgeschlossen':raise ValueError('No receipt')
    name=ocr((97,44,342,74))
    q=number(a,(151,113,255,122))
    p=number(a,(145,138,261,147))
    total=number(a,(145,163,261,172))
    if not name or p*q!=total:raise ValueError('Unclear amounts')
    return name,q,p
