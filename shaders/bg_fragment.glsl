#version 330
uniform vec2 u_resolution;
uniform float u_time;
uniform float u_temp;
uniform vec3 u_color;
out vec4 f_color;

void main() {
    vec2 st = (gl_FragCoord.xy - 0.5 * u_resolution.xy) / u_resolution.y;

    float t = u_time;

    vec2 pos1 = vec2(sin(t * 0.5) * 0.5, cos(t * 0.3) * 0.3);
    vec2 pos2 = vec2(cos(t * 0.4) * 0.6, sin(t * 0.6) * 0.35);
    vec2 pos3 = vec2(sin(t * 0.7 + 2.0) * 0.4, cos(t * 0.5 + 1.0) * 0.25);

    float d1 = length(st - pos1);
    float d2 = length(st - pos2);
    float d3 = length(st - pos3);

    float m = 1.0 / d1 + 1.0 / d2 + 1.0 / d3;

    float alpha = smoothstep(15.0, 20.0, m);

    vec3 bg = vec3(0.1, 0.1, 0.1);
    vec3 col = mix(bg, u_color, alpha);

    f_color = vec4(col, 1.0);
}