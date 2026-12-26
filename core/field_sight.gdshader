shader_type canvas_item;

// Pixel-aligned window just around the walking sprite. Keep the crown or
// canopy solid everywhere else, including the trunk and its ground shadow.
uniform vec2 actor = vec2(-4096.0);
uniform bool shadow_mask = false;
uniform bool arch = false;
varying vec2 relative;

void vertex() {
    relative = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy - actor;
}

void fragment() {
    // Surveyed DS models use opaque black for the projected shadow plane.
    // Only flagged models use this branch. Other dark ink remains opaque.
    if (shadow_mask && max(max(COLOR.r, COLOR.g), COLOR.b) < 0.001) {
        COLOR.rgb = vec3(0.116, 0.154, 0.234);
        COLOR.a *= 0.31;
    }
    vec2 d = (floor(relative) + vec2(0.5)) / vec2(9.5, 13.0);
    if (arch) {
        COLOR.a *= mix(0.12, 1.0, smoothstep(1.22, 4.4, dot(d,d)));
    } else {
        COLOR.a *= mix(0.27, 1.0, smoothstep(0.74, 1.49, dot(d, d)));
    }
}
