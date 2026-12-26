"""Known padding rectangles in the supplied B2 terrain grid.

In these three zones empty matrices carry the ordinary terrain value.
Do this before flood fill and station selection, not after generating a
rail to the largest component. Coordinates are inclusive, in local tiles.
"""
PADDING={
    63:((32,0,63,63),),
    503:((32,0,63,31),),
    504:((0,32,63,63),)
}


def seal(era,index,collision,water,grass):
    if era!="b2":return
    for l,t,r,b in PADDING.get(index,()):
        region=collision[t:b+1,l:r+1]
        assert region.shape==(b-t+1,r-l+1)
        assert not water[t:b+1,l:r+1].any() and not grass[t:b+1,l:r+1].any()
        region[:]=True
