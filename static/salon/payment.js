const configElement = document.getElementById("checkout-config");
const paymentConfig = JSON.parse(configElement.textContent);
const cardPaymentButton = document.getElementById("card-payment-button");
const qrPaymentButton = document.getElementById("qr-payment-button");
const paymentMessage = document.getElementById("payment-message");

function csrfToken() {
    return document.querySelector(".csrf-token-form input[name=csrfmiddlewaretoken]")?.value;
}

async function notifyPaymentCancelled() {
    await fetch(paymentConfig.cancelUrl, {
        method: "POST",
        headers: { "X-CSRFToken": csrfToken() },
        credentials: "same-origin",
    });
}

function openCheckout(method) {
    const checkout = new Razorpay({
        key: paymentConfig.key,
        amount: paymentConfig.amount,
        currency: "INR",
        name: paymentConfig.name,
        description: paymentConfig.description,
        order_id: paymentConfig.orderId,
        config: {
            display: {
                blocks: {
                    selected: {
                        name: method === "card" ? "Pay by card" : "UPI / Scan QR",
                        instruments: [{ method }],
                    },
                },
                hide: method === "upi" ? [{ method: "upi", flows: ["collect"] }] : [],
                sequence: ["block.selected"],
                preferences: { show_default_blocks: false },
            },
        },
        prefill: {
            name: paymentConfig.customerName,
            contact: paymentConfig.customerPhone,
        },
        theme: { color: "#c8a66b" },
        handler: async (response) => {
            paymentMessage.textContent = "Verifying your payment…";
            try {
                const result = await fetch(paymentConfig.verifyUrl, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRFToken": csrfToken(),
                    },
                    credentials: "same-origin",
                    body: JSON.stringify(response),
                });
                const data = await result.json();
                if (!result.ok) throw new Error(data.error || "Payment verification failed.");
                window.location.assign(data.redirect);
            } catch (error) {
                paymentMessage.textContent = error.message;
            }
        },
        modal: {
            ondismiss: async () => {
                await notifyPaymentCancelled();
                window.location.assign(paymentConfig.historyUrl);
            },
        },
    });

    checkout.on("payment.failed", async (response) => {
        await notifyPaymentCancelled();
        paymentMessage.textContent = response.error?.description || "Payment failed. Retry from your booking history.";
    });

    checkout.open();
}

cardPaymentButton.addEventListener("click", () => openCheckout("card"));
qrPaymentButton.addEventListener("click", () => openCheckout("upi"));

if (["card", "upi"].includes(paymentConfig.preferredMethod)) {
    openCheckout(paymentConfig.preferredMethod);
}
