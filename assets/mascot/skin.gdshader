shader_type spatial;

uniform sampler2D body_map : source_color, filter_linear_mipmap, repeat_disable;
uniform bool use_palette = false;
uniform vec4 shadow_color : source_color;
uniform vec4 highlight_color : source_color;
uniform vec4 cheek_color : source_color;
instance uniform float walk_strength = 0.0;
instance uniform float walk_phase = 0.0;

void vertex() {
	// The imported mascot's feet share the Body mesh. Fade the stride out at the ankles.
	float foot = (1.0 - smoothstep(0.08, 0.36, VERTEX.y)) * walk_strength;
	float side = sign(VERTEX.x);
	VERTEX.z += foot * side * cos(walk_phase) * 0.33;
	VERTEX.y += foot * max(0.0, side * sin(walk_phase)) * 0.19;
}

void fragment() {
	vec3 painted = texture(body_map, UV).rgb;
	ALBEDO = painted;
	if (use_palette) {
		float tone = smoothstep(0.05, 0.30, painted.g);
		float blush = smoothstep(-0.05, 0.43, painted.r - painted.b);
		ALBEDO = mix(mix(shadow_color.rgb, highlight_color.rgb, tone), cheek_color.rgb, blush);
	}
	ROUGHNESS = 0.38;
	CLEARCOAT = 0.25;
}
