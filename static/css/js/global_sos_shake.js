(function () {
    let lastX = null, lastY = null, lastZ = null;
    let shakeThreshold = 8;
    let shakeCooldown = false;

    function debug(msg) {
        console.log("[SOS Shake] " + msg);
    }

    function triggerGlobalSOS() {
        const lat = localStorage.getItem("latitude");
        const lon = localStorage.getItem("longitude");

        if (!lat || !lon || isNaN(parseFloat(lat)) || isNaN(parseFloat(lon))) {
            debug("Location missing or invalid. SOS not sent.");
            return;
        }

        fetch("/sos/", {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded",
                "X-CSRFToken": getCSRFToken()
            },
            body: new URLSearchParams({
                latitude: lat.trim(),
                longitude: lon.trim(),
                message: "Triggered by shake gesture",
                username: window.sosUsername || ""
            })
        }).then(res => {
            debug("SOS sent: " + res.status);
            alert("Shake detected! SOS sent.");
        }).catch(err => {
            debug("SOS error: " + err);
        });
    }

    function getCSRFToken() {
        const name = "csrftoken";
        const cookies = document.cookie.split(';');
        for (let cookie of cookies) {
            const trimmed = cookie.trim();
            if (trimmed.startsWith(name + '=')) {
                return trimmed.substring(name.length + 1);
            }
        }
        return '';
    }

    window.addEventListener('devicemotion', function (event) {
        if (shakeCooldown) return;

        const acc = event.accelerationIncludingGravity;
        if (!acc) return;

        if (lastX !== null && lastY !== null && lastZ !== null) {
            let deltaX = Math.abs(lastX - acc.x);
            let deltaY = Math.abs(lastY - acc.y);
            let deltaZ = Math.abs(lastZ - acc.z);

            if ((deltaX + deltaY + deltaZ) > shakeThreshold) {
                shakeCooldown = true;
                triggerGlobalSOS();

                setTimeout(() => {
                    shakeCooldown = false;
                }, 5000);
            }
        }

        lastX = acc.x;
        lastY = acc.y;
        lastZ = acc.z;
    });

    // Get location once and store
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(function (position) {
            const lat = position.coords.latitude;
            const lon = position.coords.longitude;

            if (lat !== null && lon !== null && !isNaN(lat) && !isNaN(lon)) {
                localStorage.setItem("latitude", lat.toString());
                localStorage.setItem("longitude", lon.toString());
                debug("Location stored: " + lat + ", " + lon);
            } else {
                debug("Invalid location values");
            }
        }, function (error) {
            debug("Geolocation error: " + error.message);
        });
    } else {
        debug("Geolocation not supported");
    }
})();