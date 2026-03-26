import * as satellite from 'satellite.js';

function GetTLEData(SatelliteName: string): Array<string>{
    return JSON.parse(localStorage.getItem(`TLE-${SatelliteName}`) ?? "[]");
}

function getGreenwichSiderealTime(date: Date) {
    const d = date.getUTCDate();
    const ut = date.getUTCHours() + date.getUTCMinutes() / 60 + date.getUTCSeconds() / 3600;

    const tu = (d - 1 + (ut / 24) - 2451545) / 36525;
    const gmst = 280.46061837 + 360.98564736629 * (2451545 - 2451000 + tu) + 0.000387933 * tu * tu - tu * tu * tu / 38710000;

    let gst = gmst % 360;
    if (gst < 0) {
        gst += 360;
    }

    return gst;
}

function calculateSatellitePosition(SatelliteName: string){
    const TLE: Array<string> = GetTLEData(SatelliteName);

    const satrec = satellite.twoline2satrec(TLE[0], TLE[1]);

    const now = new Date();
    const positionAndVelocity = satellite.propagate(satrec, now);
    const positionEci = positionAndVelocity.position;
    const gmst = getGreenwichSiderealTime(now);

    const positionGd = satellite.eciToGeodetic(positionEci, gmst);

    const latitude = satellite.degreesLat(positionGd.latitude);
    const longitude = satellite.degreesLong(positionGd.longitude);
    const altitude = positionGd.height;

    return [latitude, longitude, altitude];
}

export {calculateSatellitePosition};