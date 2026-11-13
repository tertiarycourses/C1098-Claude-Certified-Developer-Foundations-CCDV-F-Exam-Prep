import sys,subprocess,glob,os,shutil
from PIL import Image
pptx=sys.argv[1]; out=sys.argv[2]; dpi=sys.argv[3] if len(sys.argv)>3 else '55'; per=int(sys.argv[4]) if len(sys.argv)>4 else 12; cols=int(sys.argv[5]) if len(sys.argv)>5 else 3
subprocess.run(['soffice','--headless','--convert-to','pdf','--outdir',os.path.dirname(os.path.abspath(pptx)),pptx],capture_output=True)
pdf=pptx.replace('.pptx','.pdf')
shutil.rmtree(out,ignore_errors=True); os.makedirs(out)
subprocess.run(['pdftoppm','-r',dpi,'-png',pdf,out+'/p'])
fs=sorted(glob.glob(out+'/p-*.png')); print(len(fs),'pages')
for k in range(0,len(fs),per):
    im=[Image.open(f) for f in fs[k:k+per]]
    w,h=im[0].size; rows=(per+cols-1)//cols
    sh=Image.new('RGB',(w*cols+6*(cols-1),h*rows+6*(rows-1)),'black')
    for i,x in enumerate(im): sh.paste(x,((i%cols)*(w+6),(i//cols)*(h+6)))
    sh.save(f'{out}/sheet{k//per:02d}.png')
