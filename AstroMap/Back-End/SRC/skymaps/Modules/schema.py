schema = {
    "type": "object",
    "properties": {
        "Base": {
            "type": "object",
            "properties": {
                "Color": {
                    "type": "string",
                },
                "Selected": {
                    "type": "number",
                },
            },
            "required": [
                "Color",
                "Selected"
            ]
        },
        "Circle": {
            "type": "object",
            "properties": {
                "Color": {
                    "type": "string",
                },
                "Selected": {
                    "type": "number",
                },
            },
            "required": [
                "Color",
                "Selected"
            ]
        },
        "Stars": {
            "type": "object",
            "properties": {
                "Color": {
                    "type": "string",
                }
            },
            "required": [
                "Color",
            ]
        },
        "Text": {
            "type": "object",
            "properties": {
                "Color": {
                    "type": "string",
                },
            },
            "required": [
                "Color",
            ]
        },
        "Location": {
            "type": "string",
            "pattern": "^[a-zA-Z0-9,áéíóúüñÁÉÍÓÚÜÑ\ ]*$"
        },
        "Date": {
            "type": "string",
            "format": "date"
        },
        "Time": {
            "type": "string",
            "format": "time"
        },
    },
}