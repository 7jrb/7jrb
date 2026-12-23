"""Cards built on the codex artwork in scripts/art. They are always black, like the portrait."""
import base64, os
import kit

def picture(name, x, y, w, h):
    with open(os.path.join(kit.HERE, "art", name), "rb") as f:
        data = base64.b64encode(f.read()).decode()
    return f'<image href="data:image/jpeg;base64,{data}" x="{x}" y="{y}" width="{w}" height="{h}"/>'

def footer():
    body = ('<clipPath id="c"><rect width="846" height="432" rx="26"/></clipPath><g clip-path="url(#c)">'
            '<rect width="846" height="432" fill="#000"/>' + '<g class="pic">' + picture("footer.jpg", 0, 0, 846, 432) + "</g></g>"
            + kit.written("Thanks for reading", 48, 82, 28, .9, 1.3))
    kit.save("footer.svg", kit.svg(846, 432, "Thanks for reading",
        "A white meadow on black, petals and a butterfly rising into the empty sky.", body,
        kit.WRITE + ".pic{animation:pic 1.6s ease-out .1s backwards}@keyframes pic{from{opacity:0}}"), themed=False)

if __name__ == "__main__":
    footer()
