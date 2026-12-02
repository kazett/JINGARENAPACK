#version 330

#moj_import <minecraft:fog.glsl>
#moj_import <minecraft:dynamictransforms.glsl>
#moj_import <minecraft:projection.glsl>

in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;

uniform sampler2D Sampler2;

out float sphericalVertexDistance;
out float cylindricalVertexDistance;
out vec4 vertexColor;
out vec2 texCoord0;

// JINGARENA: marker = 2 bit terendah warna teks (diset Hud.java)
//   info  R01 G10 B11 -> geser ke tepi kanan layar (logo, tanggal, jam, team, list pemain)
//   BR    R01 G10 B10 -> naik 1 slot bossbar (19px) -> mentok atas layar
const float INFO_W = 113.0;      // harus sama dgn Hud.INFO_W
const float MARGIN = 3.0;        // jarak ke tepi kanan (px GUI)
const float BOSSBAR_SLOT = 19.0; // jarak antar bossbar (px GUI)
// DEBUG: 0 = normal. 1 = teks ber-marker diwarnai: HIJAU = shift jalan, MERAH = GUI tidak terdeteksi,
// BIRU = marker BR jalan. Kalau teks tetap putih/normal = marker tidak nyampe ke shader.
const int DEBUG = 0;

void main() {
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);
    vec4 tint = vec4(1.0);

    ivec3 c = ivec3(floor(Color.rgb * 255.0 + 0.5));
    if ((c.r & 3) == 1 && (c.g & 3) == 2 && (c.b & 3) >= 2) {
        bool orthoGui = ProjMat[3][3] > 0.5;   // ortho GUI = 1.0, perspektif dunia (nametag) = 0.0
        if (orthoGui) {
            if ((c.b & 3) == 3) {
                // setengah lebar GUI = 1 / ProjMat[0][0]; blok mulai dari tengah -> geser sampai tepi kanan blok = tepi kanan layar - MARGIN
                gl_Position.x += max(1.0 - (INFO_W + MARGIN) * ProjMat[0][0], 0.0);
                if (DEBUG == 1) tint = vec4(0.0, 1.0, 0.0, 1.0);
            } else {
                gl_Position.y -= BOSSBAR_SLOT * ProjMat[1][1];   // ProjMat[1][1] negatif -> naik
                if (DEBUG == 1) tint = vec4(0.3, 0.5, 1.0, 1.0);
            }
        } else if (DEBUG == 1) {
            tint = vec4(1.0, 0.0, 0.0, 1.0);
        }
    }

    sphericalVertexDistance = fog_spherical_distance(Position);
    cylindricalVertexDistance = fog_cylindrical_distance(Position);
    vertexColor = Color * tint * texelFetch(Sampler2, UV2 / 16, 0);
    texCoord0 = UV0;
}
