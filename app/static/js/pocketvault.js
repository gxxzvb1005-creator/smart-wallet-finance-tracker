/* PocketVault — Vanilla JS Interactions */

document.addEventListener("DOMContentLoaded", () => {
    if (window.lucide) {
        window.lucide.createIcons({ attrs: { "stroke-width": 1.75 } });
    }

    // Mobile top-navbar toggle
    const navToggle = document.getElementById("navToggle");
    const topNav = document.getElementById("topNav");
    const topUser = document.getElementById("topUser");

    if (navToggle && topNav && topUser) {
        navToggle.addEventListener("click", () => {
            topNav.classList.toggle("open");
            topUser.classList.toggle("open");
        });
    }

    // Dismiss flash messages
    document.querySelectorAll("[data-close-flash]").forEach((btn) => {
        btn.addEventListener("click", () => {
            const box = btn.closest(".flash");
            if (box) box.remove();
        });
    });

    // Confirmation dialog for destructive actions
    const deleteDialog = document.getElementById("deleteDialog");
    const deleteMsg = document.getElementById("deleteDialogMsg");
    const deleteConfirm = document.getElementById("deleteDialogConfirm");
    const deleteCancel = document.getElementById("deleteDialogCancel");
    let targetForm = null;

    if (deleteDialog && deleteMsg && deleteConfirm && deleteCancel) {
        document.querySelectorAll("form[data-confirm]").forEach((form) => {
            form.addEventListener("submit", (e) => {
                e.preventDefault();
                targetForm = form;
                deleteMsg.textContent = form.getAttribute("data-confirm");
                deleteDialog.classList.add("open");
                deleteConfirm.focus();
            });
        });

        deleteCancel.addEventListener("click", () => {
            targetForm = null;
            deleteDialog.classList.remove("open");
        });

        deleteConfirm.addEventListener("click", () => {
            if (targetForm) {
                const f = targetForm;
                targetForm = null;
                deleteDialog.classList.remove("open");
                f.submit();
            }
        });
    }

    // Edit category modal
    const catModal = document.getElementById("editCatModal");
    const catForm = document.getElementById("editCatForm");
    const catInput = document.getElementById("editCatInput");
    const catCancel = document.getElementById("editCatCancel");

    if (catModal && catForm && catInput && catCancel) {
        document.querySelectorAll("[data-edit-category]").forEach((btn) => {
            btn.addEventListener("click", () => {
                catForm.action = btn.getAttribute("data-action");
                catInput.value = btn.getAttribute("data-name") || "";
                catModal.classList.add("open");
                catInput.focus();
                catInput.select();
            });
        });
        catCancel.addEventListener("click", () => catModal.classList.remove("open"));
    }

    // Edit wallet modal
    const walModal = document.getElementById("editWalletModal");
    const walForm = document.getElementById("editWalletForm");
    const walName = document.getElementById("editWalletName");
    const walType = document.getElementById("editWalletType");
    const walOpening = document.getElementById("editWalletOpening");
    const walCancel = document.getElementById("editWalletCancel");

    if (walModal && walForm && walName && walType && walOpening && walCancel) {
        document.querySelectorAll("[data-edit-wallet]").forEach((btn) => {
            btn.addEventListener("click", () => {
                walForm.action = btn.getAttribute("data-action");
                walName.value = btn.getAttribute("data-name") || "";
                walType.value = btn.getAttribute("data-type") || "Cash";
                walOpening.value = btn.getAttribute("data-opening") || "0.00";
                walModal.classList.add("open");
                walName.focus();
            });
        });
        walCancel.addEventListener("click", () => walModal.classList.remove("open"));
    }

    // Filter category dropdown options by selected Polarity on Ledger form (BR-03)
    const polaritySelect = document.getElementById("entryPolaritySelect");
    const categorySelect = document.getElementById("entryCategorySelect");

    if (polaritySelect && categorySelect) {
        const opts = Array.from(categorySelect.querySelectorAll("option[data-polarity]"));
        function syncCategories() {
            const pol = polaritySelect.value;
            let firstMatch = null;
            let currentOk = false;
            opts.forEach((opt) => {
                const match = opt.getAttribute("data-polarity") === pol;
                opt.hidden = !match;
                opt.disabled = !match;
                if (match && !firstMatch) firstMatch = opt;
                if (match && opt.value === categorySelect.value) currentOk = true;
            });
            if (!currentOk) {
                categorySelect.value = firstMatch ? firstMatch.value : "";
            }
        }
        polaritySelect.addEventListener("change", syncCategories);
        syncCategories();
    }
});
