
/* =========================================
   LOCALHIRE - MAIN JAVASCRIPT
========================================= */

const serviceCategories = {
    
cooking: {
    title: "Cooking & Food",
    description: "Choose the cooking service you need.",
    services: [
        ["Home Cook", "images/indian cook.jfif", 500],
        ["Diet Food Preparation", "images/diet cook.jfif", 400],
        ["Party Cook", "images/party cook.jfif", 1000]
    ]
},

    
cleaning: {
    title: "Cleaning & Household",
    description: "Choose the household cleaning service you need.",
    services: [
        ["Home Cleaning", "images/home cleaning.jfif", 500],
        ["Kitchen Cleaning", "images/kitchen cleaning.jfif", 300],
        ["Bathroom Cleaning", "images/bathroom cleaning.avif", 300]
    ]
},

    
laundry: {
    title: "Washing & Laundry",
    description: "Choose a washing or laundry service.",
    services: [
        ["Clothes Washing", "images/washing.png", 200],
        ["Ironing", "images/ironing.jpg", 150],
        ["Folding Service", "images/folding.jpg", 150]
    ]
},

    
moving: {
    title: "Moving & Shifting",
    description: "Choose the moving and shifting service you need.",
    services: [
        ["House Shifting", "images/moving_shifting.png", 1500],
        ["Packing & Unpacking", "images/packing&unpacking.webp", 800],
        ["Furniture Shifting", "images/furniture shifting.jpg", 1000]
    ]
},

    
electrical: {
    title: "Electrical Services",
    description: "Choose the electrical service you need.",
    services: [
        ["Electrical Wiring", "images/electrical wiring.jpg", 500],
        ["Fan & Light Installation", "images/fan light install.jpg", 300],
        ["Electrical Repairs", "images/electrical repairs.webp", 400]
    ]
},

    
plumbing: {
    title: "Plumbing Services",
    description: "Choose the plumbing service you need.",
    services: [
        ["Tap & Faucet Repair", "images/tap&faucet.webp", 250],
        ["Pipe Leakage Repair", "images/pipe leakage.jpg", 400],
        ["Bathroom Plumbing", "images/bathroom plumbing.jpg", 500]
    ]
},

    
appliance: {
    title: "Appliance Repair",
    description: "Choose the appliance repair service you need.",
    services: [
        ["Washing Machine Repair", "images/washing machine.jpg", 500],
        ["Refrigerator Repair", "images/refrigerator repair.png", 400],
        ["AC Repair", "images/ac repair.jfif", 600]
    ]
},

   
gardening: {
    title: "Gardening & Outdoor Services",
    description: "Choose the gardening service you need.",
    services: [
        ["Garden Maintenance", "images/gardening maintainance.jpg", 400],
        ["Planting & Gardening", "images/planting and gardening.jpg", 300],
        ["Lawn Mowing", "images/lawn&moving.webp", 350]
    ]
},

    
errands: {
    title: "Errands & Assistance",
    description: "Choose the errands and assistance service you need.",
    services: [
        ["Grocery Shopping", "images/grocery shopping.png", 200],
        ["Bill Payment Assistance", "images/bill payment assistance.jpg", 150],
        ["Document & Parcel Delivery", "images/document&parcel delivery.jpg", 200]
    ]
},

    
carpentry: {
    title: "Carpentry & Furniture",
    description: "Choose the carpentry and furniture service you need.",
    services: [
        ["Furniture Repair", "images/carpentry repair.jfif", 400],
        ["Furniture Assembly", "images/furniture assembly.webp", 500],
        ["Wood Polishing", "images/wood polishing.webp", 600]
    ]
},

    
painting: {
    title: "Painting & Home Maintenance",
    description: "Choose the painting and home maintenance service you need.",
    services: [
        ["Interior Wall Painting", "images/interior wall painting.webp", 1500],
        ["Exterior Wall Painting", "images/exterior wall painting.webp", 2000],
        ["Home Maintenance & Repairs", "images/home maintanance.webp", 500]
    ]
},

    
beauty: {
    title: "Beauty & Personal Care",
    description: "Choose the beauty and personal care service you need.",
    services: [
        ["Hair Styling", "images/hairstlying.jfif", 400],
        ["Facial & Skin Care", "images/facial&skin care.avif", 500],
        ["Makeup Service", "images/makeup service.webp", 1000]
    ]
},

    
mehendi: {
    title: "Mehendi Services",
    description: "Choose the mehendi design service you need.",
    services: [
        ["Bridal Mehendi", "images/bridal mehendi.jpg", 2000],
        ["Traditional Mehendi", "images/traditional mehendi.avif", 800],
        ["Arabic Mehendi", "images/arabic mehendi.jfif", 600]
    ]
},

    
pet: {
    title: "Pet Care",
    description: "Choose the pet care service you need.",
    services: [
        ["Pet Grooming", "images/pet grooming.jpg", 500],
        ["Pet Walking", "images/dog walker.jpg", 200],
        ["Pet Sitting & Care", "images/pet sitter and pet care.jpg", 400]
    ]
},

vehicle: {
    title: "Vehicle Cleaning",
    description: "Choose a vehicle cleaning service.",
    services: [
        ["Car Cleaning", "images/vechile cleaning.png", 300],
        ["Bike Cleaning", "images/bike cleaning.jfif", 150],
        ["Interior Cleaning", "images/interior car cleaning.jfif", 500]
    ]
},

    
family: {
    title: "Child & Family Care",
    description: "Choose the family care service you need.",
    services: [
        ["Child Care", "child_care.jpg", 500],
        ["Baby Care", "images/child and family care.jfif", 600],
        ["Elderly / Old Person Care", "images/elderly care.jfif", 500]
    ]
},

    
event: {
    title: "Event Assistance",
    description: "Choose an event assistance service.",
    services: [
        ["Event Setup Assistance", "images/event setup assistance.png", 500],
        ["Guest Assistance", "images/guest assistance.png", 400],
        ["Decoration Assistance", "images/decoration assistance.png", 500]
    ]
},

    
pest: {
    title: "Pest Control",
    description: "Choose a pest control service.",
    services: [
        ["General Pest Inspection", "images/general pest inspection.webp", 500],
        ["Mosquito Control", "images/mosquito control.png", 600],
        ["Termite Inspection", "images/termite inspection control.jpg", 700]
    ]
}
};

/* CUSTOMER REVIEWS */

const customerReviews = [
    { name: "Ananya", rating: 5, text: "The booking process was simple and convenient. I found the household help I needed." },
    { name: "Rahul", rating: 5, text: "The service options were easy to understand and the booking details were clear." },
    { name: "Sravani", rating: 4, text: "I liked being able to compare different services in one place. The website was easy to use." },
    { name: "Kiran", rating: 5, text: "The home cleaning booking was straightforward. It saved time searching for local help." },
    { name: "Divya", rating: 5, text: "The categories are organised clearly, and the booking form is simple to complete." },
    { name: "Arjun", rating: 4, text: "A useful platform for exploring local services and checking sample prices." },
    { name: "Meghana", rating: 5, text: "I could quickly find the type of assistance I was looking for. The layout is clear." },
    { name: "Sai", rating: 5, text: "The service cards make it easy to browse the available options." }
];

let currentHeroImage = 0;
let heroAutoSlideTimer = null;
let reviewScrollTimer = null;


/* HERO SLIDESHOW */

function showHeroImage(index) {
    const slides = document.querySelectorAll(".hero-slide");
    if (!slides.length) return;

    currentHeroImage = (index + slides.length) % slides.length;

    slides.forEach((slide, i) => {
        slide.classList.toggle("active-slide", i === currentHeroImage);
    });

    document.querySelectorAll(".hero-dot").forEach((dot, i) => {
        dot.classList.toggle("active", i === currentHeroImage);
    });
}

function changeHeroImage(direction) {
    showHeroImage(currentHeroImage + direction);
    startHeroAutoSlide();
}

function startHeroAutoSlide() {
    clearInterval(heroAutoSlideTimer);

    if (document.querySelectorAll(".hero-slide").length < 2) return;

    heroAutoSlideTimer = setInterval(() => {
        showHeroImage(currentHeroImage + 1);
    }, 3000);
}

function createHeroDots() {
    const holder = document.getElementById("hero-dots");
    const slides = document.querySelectorAll(".hero-slide");

    if (!holder) return;

    holder.innerHTML = "";

    slides.forEach((slide, index) => {
        const dot = document.createElement("button");
        dot.type = "button";
        dot.className = "hero-dot";
        dot.setAttribute("aria-label", `Show slide ${index + 1}`);

        dot.addEventListener("click", () => {
            showHeroImage(index);
            startHeroAutoSlide();
        });

        holder.appendChild(dot);
    });

    showHeroImage(0);
}


/* SERVICE SUBCATEGORIES */

function showSubcategories(categoryId) {
    const category = serviceCategories[categoryId];
    const section = document.getElementById("subcategory-section");
    const grid = document.getElementById("subcategory-grid");

    if (!category || !section || !grid) return;

    document.getElementById("subcategory-heading").textContent = category.title;
    document.getElementById("subcategory-description").textContent = category.description;

    grid.innerHTML = "";

    category.services.forEach(([name, image, price]) => {
        const card = document.createElement("article");
        card.className = "service-card sub-service-card";

        const img = document.createElement("img");
        img.src = `/static/${image}`;
        img.alt = name;
        img.loading = "lazy";

        const content = document.createElement("div");
        content.className = "service-card-content";

        const heading = document.createElement("h3");
        heading.textContent = name;

        const priceText = document.createElement("p");
        priceText.className = "service-price";
        priceText.textContent = `Starting from ₹${price}`;

        const rating = document.createElement("p");
        rating.className = "sample-rating";
        rating.textContent = "★★★★★  4.8/5";

        const button = document.createElement("button");
        button.type = "button";
        button.className = "book-button";
        button.textContent = "Book Now";
        button.addEventListener("click", () => openBooking(name, price));

        content.append(heading, priceText, rating, button);
        card.append(img, content);
        grid.appendChild(card);
    });

    section.hidden = false;
    section.scrollIntoView({ behavior: "smooth", block: "start" });
}

function backToCategories() {
    document.getElementById("subcategory-section").hidden = true;
    document.getElementById("services").scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}


/* SEARCH */

function filterCategories() {
    const search = document.getElementById("service-search");
    const cards = document.querySelectorAll("#main-services-grid .service-card");
    const noResults = document.getElementById("no-service-results");

    if (!search || !noResults) return;

    const term = search.value.trim().toLowerCase();
    let visibleCount = 0;

    cards.forEach(card => {
        const matches = card.dataset.name.toLowerCase().includes(term);
        card.hidden = !matches;
        if (matches) visibleCount++;
    });

    noResults.hidden = visibleCount !== 0;
}

function searchServices() {
    const heroSearch = document.getElementById("hero-search-input");
    const serviceSearch = document.getElementById("service-search");

    if (!heroSearch || !serviceSearch) return;

    serviceSearch.value = heroSearch.value;
    filterCategories();

    document.getElementById("services").scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}


/* BOOKING */

function showBookingForm() {
    const section = document.getElementById("booking-form");
    section.hidden = false;
    section.scrollIntoView({ behavior: "smooth", block: "start" });
}


function openBooking(serviceName, price) {
    document.getElementById("booking-service").value = serviceName;

    document.getElementById("booking-price").value = price;

    showBookingForm();

    document.getElementById("booking-message").textContent =
        `Selected Service: ${serviceName} | Starting Price: ₹${price}`;
}

function shareCurrentLocation() {
    const message = document.getElementById("location-message");

    if (!navigator.geolocation) {
        message.textContent = "Location sharing is not supported by this browser.";
        return;
    }

    message.textContent = "Requesting your location permission...";

    navigator.geolocation.getCurrentPosition(
        position => {
            document.getElementById("latitude").value = position.coords.latitude;
            document.getElementById("longitude").value = position.coords.longitude;
            message.textContent = "Location added to the booking form.";
        },
        () => {
            message.textContent = "Location was not shared. You can enter your address manually.";
        },
        { enableHighAccuracy: true, timeout: 10000 }
    );
}




async function handleBookingSubmit(event) {
    event.preventDefault();

    const form = event.currentTarget;
    const message = document.getElementById("booking-message");

    const start = document.getElementById("booking-start").value;
    const end = document.getElementById("booking-end").value;

    if (start && end && end <= start) {
        message.textContent =
            "Please choose an end time later than the start time.";
        message.className = "form-message error-message";
        return;
    }

    const formData = new FormData(form);
    const bookingData = Object.fromEntries(formData.entries());
    // Combine all address fields into one complete address
bookingData.address = [
    bookingData.house_number,
    bookingData.street_name,
    bookingData.area,
    bookingData.city,
    bookingData.district,
    bookingData.state,
    bookingData.pin_code ? "PIN: " + bookingData.pin_code : ""
]
.filter(Boolean)
.join(", ");

    try {
        message.textContent = "Submitting your booking...";
        message.className = "form-message";

        const response = await fetch("/book", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(bookingData)
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.message || "Booking failed.");
        }

        // Save booking ID for OTP verification
        const bookingId = result.booking_id;

        // Display booking details
        const bookingDate = new Date(
            bookingData.booking_date + "T00:00:00"
        ).toLocaleDateString("en-IN", {
            day: "2-digit",
            month: "long",
            year: "numeric"
        });

        const formatTime = time => {
            return new Date("1970-01-01T" + time).toLocaleTimeString(
                "en-IN",
                {
                    hour: "numeric",
                    minute: "2-digit",
                    hour12: true
                }
            );
        };

        message.textContent =
            "BOOKING RECEIVED!\n\n" +
            "Booking ID: " + bookingId + "\n" +
            "Customer: " + bookingData.customer_name + "\n" +
            "Service: " + bookingData.service + "\n" +
            "Date: " + bookingDate + "\n" +
            "Time: " + formatTime(start) + " - " + formatTime(end) +
            "\nMobile: " + bookingData.phone +
            "\n\nPlease check your email for the six-digit verification OTP.";

        message.style.whiteSpace = "pre-line";
        message.className = "form-message success-message";

        // Create OTP verification panel
        let otpPanel = document.getElementById("booking-otp-panel");

        if (!otpPanel) {
            otpPanel = document.createElement("div");
            otpPanel.id = "booking-otp-panel";
            form.insertAdjacentElement("afterend", otpPanel);
        }

        otpPanel.innerHTML = `
            <h3>Booking Verification</h3>
            <p>Enter the six-digit OTP sent to your email address.</p>

            <input
                type="text"
                id="booking-otp-input"
                placeholder="Enter 6-digit OTP"
                maxlength="6"
                inputmode="numeric"
                autocomplete="one-time-code"
            >

            <button type="button" id="verify-booking-otp-button">
                Verify OTP
            </button>
            <button type="button" id="resend-booking-otp-button">
    Resend OTP
</button>

            <p id="booking-otp-message" class="form-message"></p>
        `;

        otpPanel.hidden = false;

        // Prevent another booking submission while verifying
        form.hidden = true;

        const otpInput = document.getElementById("booking-otp-input");

const verifyButton = document.getElementById(
    "verify-booking-otp-button"
);

const otpMessage = document.getElementById(
    "booking-otp-message"
);

const resendButton = document.getElementById(
    "resend-booking-otp-button"
);


        verifyButton.addEventListener("click", async () => {
            const otp = otpInput.value.trim();

            if (!/^\d{6}$/.test(otp)) {
                otpMessage.textContent =
                    "Please enter a valid six-digit OTP.";
                otpMessage.className = "form-message error-message";
                return;
            }

            try {
                verifyButton.disabled = true;
                otpMessage.textContent = "Verifying OTP...";

                const verifyResponse = await fetch(
                    "/verify-booking-otp",
                    {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            booking_id: bookingId,
                            otp: otp
                        })
                    }
                );

                const verifyResult = await verifyResponse.json();

                if (!verifyResponse.ok || !verifyResult.success) {
                    throw new Error(
                        verifyResult.message || "OTP verification failed."
                    );
                }

                otpMessage.textContent =
                   "Email address verified successfully!";

                otpMessage.className =
                    "form-message success-message";

                otpInput.disabled = true;
                verifyButton.hidden = true;

            } catch (error) {
                otpMessage.textContent = error.message;
                otpMessage.className = "form-message error-message";
                verifyButton.disabled = false;
            }
        });
        resendButton.addEventListener("click", async () => {
    try {
        resendButton.disabled = true;
        otpMessage.textContent = "Sending a new OTP...";

        const response = await fetch("/resend-booking-otp", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                booking_id: bookingId
            })
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.message || "Unable to resend OTP.");
        }

        otpMessage.textContent = result.message;
        otpMessage.className = "form-message success-message";

    } catch (error) {
        otpMessage.textContent = error.message;
        otpMessage.className = "form-message error-message";
    } finally {
        resendButton.disabled = false;
    }
});

    } catch (error) {
        message.textContent =
            error.message || "Unable to submit booking.";

        message.className = "form-message error-message";
    }
}

/* CUSTOMER REVIEWS */

function createReviewCards() {
    const container = document.getElementById("reviews-container");
    if (!container) return;

    container.innerHTML = "";

    const allReviews = [...customerReviews, ...customerReviews];

    allReviews.forEach(review => {
        const card = document.createElement("article");
        card.className = "review-card";

        const stars = "★".repeat(review.rating) + "☆".repeat(5 - review.rating);

        card.innerHTML = `
            <div class="review-stars">${stars}</div>
            <h3></h3>
            <p class="review-text"></p>
        `;

        card.querySelector("h3").textContent = review.name;
        card.querySelector(".review-text").textContent = `“${review.text}”`;

        container.appendChild(card);
    });
}

function startReviewAutoScroll() {
    const container = document.getElementById("reviews-container");

    if (!container || container.children.length <= customerReviews.length) return;

    clearInterval(reviewScrollTimer);

    reviewScrollTimer = setInterval(() => {
        if (container.matches(":hover")) return;

        container.scrollLeft += 1;

        const halfway = container.scrollWidth / 2;

        if (container.scrollLeft >= halfway) {
            container.scrollLeft = 0;
        }
    }, 20);
}

function scrollReviews(direction) {
    const container = document.getElementById("reviews-container");
    if (!container) return;

    container.scrollBy({
        left: direction * 320,
        behavior: "smooth"
    });
}


/* LOGIN POPUP */

function openLogin() {
    document.getElementById("login-overlay").hidden = false;
}

function closeLogin() {
    document.getElementById("login-overlay").hidden = true;
}

function demoLogin(event) {
    event.preventDefault();

    document.getElementById("login-message").textContent =
        "This is a demo login screen. Actual account login and OTP verification need backend integration.";
}


/* PAGE INITIALIZATION */

document.addEventListener("DOMContentLoaded", () => {
    createHeroDots();
    startHeroAutoSlide();

    createReviewCards();
    startReviewAutoScroll();

    const search = document.getElementById("service-search");
    if (search) {
        search.addEventListener("input", filterCategories);
    }

    const form = document.getElementById("service-booking-form");
    if (form) {
        form.addEventListener("submit", handleBookingSubmit);
    }

    const dateInput = document.getElementById("booking-date");

    if (dateInput) {
        const today = new Date();
        const localDate = new Date(
            today.getTime() - today.getTimezoneOffset() * 60000
        ).toISOString().split("T")[0];

        dateInput.min = localDate;
    }
});
