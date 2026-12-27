"""ENT book: printed page <-> PDF page. Measured 2026-12-27 from the printed page numbers (read by program, gaps confirmed on the photos).
PDF 338 is a second scan of printed page 335 (same as PDF 337): DUP."""
RUNS=[(15,15,14),(16,22,13),(23,39,11),(40,77,10),(78,161,8),(162,256,7),(257,257,6),(258,282,5),(283,283,4),(284,332,3),(333,337,2),(339,382,3),(383,395,2),(396,396,1),(397,409,0),(410,410,-1),(411,439,-2),(440,464,-3),(465,517,-4),(518,518,-5),(519,575,-6)]
DUP={338:337}
def printed(pdf):
    if pdf in DUP:return printed(DUP[pdf])
    for a,b,o in RUNS:
        if a<=pdf<=b:return pdf-o
    return None                      # 1-14: cover, title, contents (xi-xiii), competency map (roman numbers)
if __name__=='__main__':
    seen=[printed(p) for p in range(15,577) if p not in DUP];print('printed',seen[0],'to',seen[-1],'| never scanned:',[x for x in range(1,seen[-1]+1) if x not in seen],'| double:',len(seen)-len(set(seen)))
