// >> Vue
import {ref} from "vue";
// >> Axios
import axios, {AxiosResponse} from "axios";
// >> Lodash
import {throttle} from 'lodash';
// >> Leaflet
import {LeafletMouseEvent} from "leaflet";

interface LocationInterface {
    lat: number;
    lng: number;
}

const locationMap = ref()
const markerPosition = ref()

const getLocation = async (latlng: LocationInterface) => {
    const {lat, lng}: LocationInterface = latlng;
    const url = `https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=${lat}&lon=${lng}`;
    const location: AxiosResponse = await axios.get(url)
    return location.data;
}

const onMapClick = async (event: LeafletMouseEvent) => {
    let city: string;
    markerPosition.value = event.latlng;
    const location = await getLocation(markerPosition.value);

    if (location) {
        const {address} = location;
        const {country, state} = address;

        if(address.city) {
            city = address.city;
        } else if(address.county) {
            city = address.county;
        } else {
            city = address.county;
        }

        const completeAddress = `${city}, ${state}, ${country}`;
        locationMap.value = completeAddress;
    } else {
        console.log("No se pudo obtener la ubicación");
    }
}

const throttleMapClick = throttle(onMapClick, 2000);

export {throttleMapClick, markerPosition, locationMap}
