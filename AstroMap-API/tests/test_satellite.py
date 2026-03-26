import pytest
from unittest.mock import patch
from fastapi import status


@pytest.mark.parametrize(
    "mock_return_value,expected_status_code,expected_response",
    [
        (
            {
                "data": [
                    {"id": 1, "name": "SATELLITE1"},
                    {"id": 2, "name": "SATELLITE2"},
                ],
                "status_code": status.HTTP_200_OK,
                "error": False,
            },
            200,
            [{"id": 1, "name": "SATELLITE1"}, {"id": 2, "name": "SATELLITE2"}],
        ),
        (
            {
                "status_code": status.HTTP_204_NO_CONTENT,
                "error": True,
                "detail": "Satellites not found",
            },
            204,
            {"detail": "Satellites not found"},
        ),
        (
            {
                "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                "error": True,
                "detail": "Error to comunicate with the API server",
            },
            500,
            {"detail": "Error to comunicate with the API server"},
        ),
    ],
)
def test_get_all_etl_data(
    client, mock_return_value, expected_status_code, expected_response
):
    """Test the GET /satellites/tle endpoint with different scenarios."""
    with patch(
        "Modules.Satellites.API.get_all_tle_data", return_value=mock_return_value
    ):
        response = client.get("/satellites/tle")
        assert response.status_code == expected_status_code
        if expected_status_code == status.HTTP_204_NO_CONTENT:
            # En un 204 no debe haber body
            assert response.content == b""
        elif not mock_return_value["error"]:
            assert response.json() == expected_response
        else:
            assert response.json() == expected_response


@pytest.mark.parametrize(
    "satellite_name,mock_return_value,expected_status_code,expected_response",
    [
        (
            "SATELLITE1",
            {
                "data": {
                    "name": "SATELLITE1",
                    "info": "Test satellite",
                    "tle_line_1": "1 12345U 98067A   20316.41516162  .00001589  00000+0  36499-4 0  9995",
                    "tle_line_2": "2 12345  51.6454 339.9628 0001882  94.8340 265.2864 15.49409607254842",
                },
                "status_code": status.HTTP_200_OK,
                "error": False,
            },
            200,
            {
                "name": "SATELLITE1",
                "info": "Test satellite",
                "tle_line_1": "1 12345U 98067A   20316.41516162  .00001589  00000+0  36499-4 0  9995",
                "tle_line_2": "2 12345  51.6454 339.9628 0001882  94.8340 265.2864 15.49409607254842",
            },
        ),
        (
            "NONEXISTENT",
            {
                "status_code": status.HTTP_404_NOT_FOUND,
                "error": True,
                "detail": "Satellite not found",
            },
            404,
            {"detail": "Satellite not found"},
        ),
        (
            "ERROR_SATELLITE",
            {
                "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                "error": True,
                "detail": "Error to comunicate with the API server",
            },
            500,
            {"detail": "Error to comunicate with the API server"},
        ),
    ],
)
def test_get_tle_data_by_name(
    client, satellite_name, mock_return_value, expected_status_code, expected_response
):
    """Test the GET /satellites/tle/{name} endpoint with different scenarios."""
    with patch(
        "Modules.Satellites.API.get_tle_data_by_name", return_value=mock_return_value
    ):
        response = client.get(f"/satellites/tle/{satellite_name}")
        assert response.status_code == expected_status_code
        if not mock_return_value.get("error", True):
            assert response.json() == expected_response
        else:
            assert response.json() == expected_response


@pytest.mark.parametrize(
    "mock_get_all_return,mock_get_by_name_return,expected_status",
    [
        # Both endpoints return successful responses
        (
            {
                "data": [{"id": 1, "name": "SATELLITE1"}],
                "status_code": status.HTTP_200_OK,
                "error": False,
            },
            {
                "data": {"name": "SATELLITE1", "info": "Test satellite"},
                "status_code": status.HTTP_200_OK,
                "error": False,
            },
            [200, 200],
        ),
        # Both endpoints return error responses
        (
            {
                "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                "error": True,
                "detail": "Error to comunicate with the API server",
            },
            {
                "status_code": status.HTTP_404_NOT_FOUND,
                "error": True,
                "detail": "Satellite not found",
            },
            [500, 404],
        ),
    ],
)
def test_integration_satellite_endpoints(
    client, mock_get_all_return, mock_get_by_name_return, expected_status
):
    """Test the integration between satellite endpoints."""
    with patch(
        "Modules.Satellites.API.get_all_tle_data", return_value=mock_get_all_return
    ):
        response_all = client.get("/satellites/tle")
        assert response_all.status_code == expected_status[0]

        # If we got a successful response with satellite data, test the by-name endpoint
        if not mock_get_all_return["error"] and response_all.status_code == 200:
            satellite_name = response_all.json()[0]["name"]

            with patch(
                "Modules.Satellites.API.get_tle_data_by_name",
                return_value=mock_get_by_name_return,
            ):
                response_by_name = client.get(f"/satellites/tle/{satellite_name}")
                assert response_by_name.status_code == expected_status[1]
