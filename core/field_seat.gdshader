shader_type canvas_item;
uniform bool turned;

void fragment(){
    // Sample the active outfit at its normal pixel density. The side
    // frames face left in the sheet and are mirrored by Sprite2D.
    vec2 p=UV;
    vec2 texel=UV/TEXTURE_PIXEL_SIZE;
    if(turned && texel.y>=27.0){
        p.x+=min(3.0,floor(texel.y)-26.0)*TEXTURE_PIXEL_SIZE.x;
    }
    COLOR=texture(TEXTURE,p);
    if(floor(texel.x/16.0)!=floor(p.x/TEXTURE_PIXEL_SIZE.x/16.0)){
        COLOR.a=0.0;
    }
}
