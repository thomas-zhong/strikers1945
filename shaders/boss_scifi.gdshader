shader_type canvas_item;

// Restrained Cinematic Star Trek Boss Deflector Shield Shimmer + Overheat Shader (0 extra draw calls!)
// Designed for continuous auto-fire: NEVER washes out the AgX Aztec metallic hull detail!
uniform float flash_amount : hint_range(0.0, 1.0) = 0.0;
uniform float shield_flash : hint_range(0.0, 1.0) = 0.0;
uniform float overheat : hint_range(0.0, 1.0) = 0.0;
uniform float time_sec = 0.0;

void fragment() {
	vec4 tex = texture(TEXTURE, UV);
	if (tex.a < 0.01) {
		COLOR = vec4(0.0);
	} else {
		vec3 col = tex.rgb;
		// 1. Subtle Starfleet cyan holographic deflector scanline ripple on impact (preserves full hull detail!)
		if (shield_flash > 0.001) {
			float wave = 0.5 + 0.5 * sin((UV.y * 46.0 - time_sec * 32.0) + sin(UV.x * 28.0) * 1.3);
			float grid = smoothstep(0.76, 0.99, wave);
			col += vec3(0.10, 0.58, 0.88) * grid * shield_flash * 0.42;
		}
		// 2. Low-HP Form 2 reactor plasma overheat ember pulse
		if (overheat > 0.001) {
			float pulse = 0.5 + 0.5 * sin(time_sec * 9.0 + UV.y * 7.0);
			float luma = dot(tex.rgb, vec3(0.299, 0.587, 0.114));
			col += vec3(0.45, 0.08, 0.03) * overheat * pulse * (0.20 + 0.35 * luma);
		}
		// 3. Crisp restrained impact specular pop (keeps metallic Aztec plates & gold deflector 100% readable!)
		col += vec3(0.20, 0.22, 0.26) * flash_amount;
		COLOR = vec4(col, tex.a);
	}
}
