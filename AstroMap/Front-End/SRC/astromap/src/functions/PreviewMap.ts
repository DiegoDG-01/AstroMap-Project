// mounted.ts
import {ref, Ref} from 'vue';
import {fabric} from 'fabric';

// Main canvas object
let canvas: fabric.Canvas;
// Canvas container from HTML template
const canvasContainer: Ref = ref(null);

// Image object
let image_base: fabric.Image;
let image_circle: fabric.Image;

// Text objects
let textObjectDateTime: fabric.Text;
let textObjectLocation: fabric.Text;

let assets_loaded: any;
const config_skymap: any = {
    'Base': {
        'Color': 'Black',
        'Selected': 0,
    },
    'Circle': {
        'Color': 'White',
        'Selected': 0,
    },
    'Stars': {
        'Color': 'White',
    },
    'Text': {
        'Color': 'White',
    },
}

async function loadEssentialsAssets() {
    const types: any = {
        'Base': {
            'White': [],
            'Black': [],
        },
        'Circles': {
            'White': [],
            'Black': [],
        },
    }

    const imagePaths = import.meta.glob('../assets/skymap/design/**/*.webp');

    await Promise.all(
        Object.values(imagePaths).map(async (path) => {
            const module = await path();
            const type = path.name.split('/')[4];
            const color = path.name.split('/')[5];

            types[type][color].push(module.default); // Almacena la imagen importada
        })
    );

    return types;
}

const setupCanvas = () => {

    loadEssentialsAssets()
        .then(types => {
            assets_loaded = types;

            if (canvasContainer.value) {
                canvas = new fabric.Canvas('canvas');
                canvas.setWidth(canvasContainer.value['offsetWidth']);
            }

            setBase('Base', config_skymap['Base']['Color'], config_skymap['Base']['Selected']);
            setCircle('Circles', config_skymap['Circle']['Color'], config_skymap['Circle']['Selected']);

            canvas.renderAll();
        })
        .catch((error) => {
            console.error(error);

        });
}


const setBase = (type: string, color: string, index: number) => {

    if (image_base) {
        canvas.remove(image_base);
    }

    fabric.Image.fromURL(assets_loaded[type][color][index], (img) => {
        image_base = img.scaleToWidth(canvasContainer.value['offsetWidth']);

        image_base.set({
            selectable: false,
        });

        canvas.setDimensions({
            width: canvasContainer.value['offsetWidth'],
            height: image_base.getScaledHeight(),
        });

        canvas.add(image_base);
    });
}

const setCircle = (type: string, color: string, index: number) => {

    if (image_circle) {
        canvas.remove(image_circle);
    }

    fabric.Image.fromURL(assets_loaded[type][color][index], (img) => {
        image_circle = img.scaleToWidth(canvasContainer.value['offsetWidth']);

        image_circle.set({
            selectable: false,
        });

        canvas.setDimensions({
            width: canvasContainer.value['offsetWidth'],
            height: image_circle.getScaledHeight(),
        });

        canvas.add(image_circle);
    });
}

const setDateTime = (text: string) => {
    if (textObjectDateTime) {
        canvas.remove(textObjectDateTime);
    }

    textObjectDateTime = new fabric.Text(text, {
        // Position
        left: image_base.getScaledWidth() / 2,
        top: image_base.getScaledHeight() - (image_base.getScaledHeight() / 8.25),
        fontSize: 12,
        fill: config_skymap['Text']['Color'],
        selectable: false,
        originX: 'center',
        fontFamily: 'Helvetica',
    });
    canvas.add(textObjectDateTime);
    canvas.renderAll();
}

const setLocation = (text: string) => {

    if (textObjectLocation) {
        canvas.remove(textObjectLocation);
    }

    textObjectLocation = new fabric.Text(text, {
        left: image_base.getScaledWidth() / 2,
        top: image_base.getScaledHeight() - (image_base.getScaledHeight() / 7),
        fontSize: 12,
        fill: config_skymap['Text']['Color'],
        selectable: false,
        originX: 'center',
        fontFamily: 'Helvetica',
    });
    canvas.add(textObjectLocation);
    canvas.renderAll();
}


const changeBase = (direction: boolean) => {
//     true = forward >> | false = back   <<
    let index = config_skymap.Base.Selected;

    if (direction) {
        if (index < assets_loaded['Base'][config_skymap['Base']['Color']].length - 1) {
            config_skymap.Base.Selected = ++index;
        }
    } else {
        if (index > 0) {
            config_skymap.Base.Selected = --index;
        }
    }

    setBase('Base', config_skymap['Base']['Color'], config_skymap['Base']['Selected']);
    setCircle('Circles', config_skymap['Circle']['Color'], config_skymap['Circle']['Selected']);

    canvas.renderAll();
}

const changeCircle = (direction: boolean) => {
    let index = config_skymap.Circle.Selected;

    if (direction) {
        if (index < assets_loaded['Circles'][config_skymap['Circle']['Color']].length - 1) {
            config_skymap.Circle.Selected = ++index;
        }
    } else {
        if (index > 0) {
            config_skymap.Circle.Selected = --index;
        }
    }
    setCircle('Circles', config_skymap['Circle']['Color'], config_skymap['Circle']['Selected']);
}

const changeColor = (color: boolean) => {
// true = white | false = black

    if (color) {
        config_skymap['Base']['Color'] = 'White';
        config_skymap['Circle']['Color'] = 'Black';
        config_skymap['Stars']['Color'] = 'Black';
        config_skymap['Text']['Color'] = 'Black';
    } else {
        config_skymap['Base']['Color'] = 'Black';
        config_skymap['Circle']['Color'] = 'White';
        config_skymap['Stars']['Color'] = 'White';
        config_skymap['Text']['Color'] = 'White';
    }

    if (config_skymap['Base']['Selected'] > assets_loaded['Base'][config_skymap['Base']['Color']].length - 1) {
        config_skymap['Base']['Selected'] = assets_loaded['Base'][config_skymap['Base']['Color']].length - 1;
    }

    setBase('Base', config_skymap['Base']['Color'], config_skymap['Base']['Selected']);
    setCircle('Circles', config_skymap['Circle']['Color'], config_skymap['Circle']['Selected']);
}

const getConfig = () => {
    return config_skymap;
}

export {setupCanvas, setDateTime, setLocation, changeBase, changeCircle, changeColor, getConfig, canvasContainer};