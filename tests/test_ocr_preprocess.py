from PIL import Image

from targemly.ocr import preprocess_image


def _dark_dialogue_box():
    # Light text-ish stripes on a dark background, like a game dialogue box
    img = Image.new("RGB", (400, 100), (10, 10, 30))
    for y in (30, 55):
        for x in range(30, 370):
            img.putpixel((x, y), (240, 240, 240))
    return img


def test_preprocess_upscales_and_binarises():
    out = preprocess_image(_dark_dialogue_box())
    assert out.mode == "L"
    assert out.width > 400  # upscaled
    values = set(out.getdata())
    assert values <= {0, 255}  # fully binarised


def test_preprocess_inverts_dark_background():
    out = preprocess_image(_dark_dialogue_box())
    # After inversion + threshold the background (majority) is white
    pixels = list(out.getdata())
    assert pixels.count(255) > pixels.count(0)


def test_preprocess_light_background_stays_light():
    img = Image.new("RGB", (1600, 200), (250, 250, 250))
    out = preprocess_image(img)
    pixels = list(out.getdata())
    assert pixels.count(255) > pixels.count(0)
    assert out.width >= 1600  # border added, no downscale
