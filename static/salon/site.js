const menuButton = document.querySelector(".menu");
const navigation = document.getElementById("nav");

if (menuButton && navigation) {
    menuButton.addEventListener("click", () => {
        const menuIsOpen = navigation.classList.toggle("open");
        menuButton.setAttribute("aria-expanded", String(menuIsOpen));
        menuButton.setAttribute(
            "aria-label",
            menuIsOpen ? "Close menu" : "Open menu",
        );
    });
}

document.addEventListener("click", (event) => {
    const button = event.target.closest("[data-toggle-password]");
    if (!button) return;
    const input = document.getElementById(button.dataset.togglePassword);
    if (!input) return;
    const showPassword = input.type === "password";
    input.type = showPassword ? "text" : "password";
    button.textContent = showPassword ? "Hide password" : "Show password";
    button.setAttribute("aria-pressed", String(showPassword));
});

const serviceSelect = document.getElementById("id_service");
const staffSelect = document.getElementById("id_staff");
const servicePrice = document.getElementById("service-price");
const discountRow = document.getElementById("discount-row");
const couponDiscount = document.getElementById("coupon-discount");
const estimatedTotal = document.getElementById("estimated-total");
const couponMessage = document.getElementById("coupon-message");
const couponInput = document.getElementById("id_coupon_code");
const bookingForm = document.getElementById("appointment-form");
const staffOptionsUrl = bookingForm?.dataset.staffOptionsUrl;
const onlineMethodPreview = document.getElementById("online-method-preview");

function updateOnlineMethodPreview() {
    if (!bookingForm || !onlineMethodPreview) return;
    const selectedPayment = bookingForm.querySelector('input[name="payment_method"]:checked');
    const onlineSelected = selectedPayment?.value === "online";
    onlineMethodPreview.hidden = !onlineSelected;
    onlineMethodPreview.querySelectorAll('input[name="online_payment_type"]').forEach((input) => {
        input.required = onlineSelected;
    });
}

if (bookingForm && onlineMethodPreview) {
    bookingForm.querySelectorAll('input[name="payment_method"]').forEach((input) => {
        input.addEventListener("change", updateOnlineMethodPreview);
    });
    updateOnlineMethodPreview();
}

function formatPrice(amount) {
    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR",
        maximumFractionDigits: 2,
    }).format(Number(amount));
}

async function updateServiceDetails(preserveStaff = false) {
    if (!serviceSelect || !staffSelect || !staffOptionsUrl) {
        return;
    }

    const serviceId = serviceSelect.value;
    const selectedStaffId = preserveStaff ? staffSelect.value : "";
    staffSelect.replaceChildren(new Option("Choose a staff member", ""));

    if (!serviceId) {
        if (servicePrice) {
            servicePrice.textContent = "Select a service";
        }
        if (discountRow) {
            discountRow.hidden = true;
        }
        if (estimatedTotal) {
            estimatedTotal.textContent = "—";
        }
        if (couponMessage) {
            couponMessage.textContent = "";
        }
        return;
    }

    staffSelect.disabled = true;
    try {
        const endpoint = new URL(staffOptionsUrl, window.location.origin);
        endpoint.searchParams.set("service", serviceId);
        if (couponInput?.value.trim()) {
            endpoint.searchParams.set("coupon", couponInput.value.trim());
        }
        const response = await fetch(endpoint);
        if (!response.ok) {
            throw new Error("Unable to load artists for this service.");
        }

        const data = await response.json();
        for (const member of data.staff) {
            staffSelect.add(new Option(`${member.name} · ${member.role}`, member.id));
        }
        if (selectedStaffId) {
            staffSelect.value = selectedStaffId;
        }

        if (servicePrice && data.service) {
            servicePrice.textContent = `${formatPrice(data.service.price)} · ${data.service.duration} min`;
            estimatedTotal.textContent = formatPrice(data.service.total);
            discountRow.hidden = Number(data.service.discount) <= 0;
            couponDiscount.textContent = `−${formatPrice(data.service.discount)}`;
            couponMessage.textContent = data.coupon_message;
        }
    } catch (error) {
        if (servicePrice) {
            servicePrice.textContent = error.message;
        }
    } finally {
        staffSelect.disabled = false;
    }
}

if (serviceSelect && staffSelect) {
    serviceSelect.addEventListener("change", updateServiceDetails);
    if (serviceSelect.value) {
        updateServiceDetails(true);
    }
}

if (couponInput) {
    couponInput.addEventListener("change", () => updateServiceDetails(true));
    couponInput.addEventListener("blur", () => updateServiceDetails(true));
}
