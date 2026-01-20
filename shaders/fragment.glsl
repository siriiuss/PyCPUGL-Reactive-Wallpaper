#version 330
uniform vec2 u_resolution;
uniform float u_time;
uniform float u_temp;

out vec4 f_color;

float random (in vec2 _st) {
    return fract(sin(dot(_st.xy, vec2(12.9898,78.233))) * 43758.5453123);
}

void main() {
    vec2 st = gl_FragCoord.xy / u_resolution.xy;
    st.x *= u_resolution.x / u_resolution.y;


    float speed = u_time * (0.5 + (u_temp / 50.0));

    vec3 color = vec3(0.0);
    float d = 0.0;

    for(int i = 0; i < 5; i++) {
        float t = speed + float(i)*10.0;

        vec2 pos = vec2(0.5) + vec2(
            sin(t * 0.8 + float(i)) * 0.3,
            cos(t * 0.5 + float(i)*1.5) * 0.2
        );

        float dist = distance(st, pos);
        d += 0.08 / dist;
    }


    float mask = smoothstep(0.9, 1.1, d);


    vec3 coldColor = vec3(0.3, 0.0, 0.8);
    vec3 hotColor = vec3(1.0, 0.2, 0.1);

    vec3 finalColor = mix(coldColor, hotColor, clamp((u_temp - 40.0) / 40.0, 0.0, 1.0));

    f_color = vec4(finalColor * mask, 1.0);
}