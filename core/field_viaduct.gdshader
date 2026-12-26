shader_type canvas_item;
// Every moving part uses the same fixed opening as the bridge parapet.
uniform vec2 opening = vec2(-8.0);
uniform float entering = 0.0;
varying float coordinate;

void vertex() {
    coordinate = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).x;
}

void fragment() {
    float edge = min(coordinate - opening.x, opening.y - coordinate);
    COLOR.a *= 1.0 - entering * smoothstep(-2.0, 5.0, edge);
}
