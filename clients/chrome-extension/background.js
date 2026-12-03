const MENU_ID = 'translate-darija';

chrome.runtime.onInstalled.addListener(() => {
    chrome.sidePanel.setPanelBehavior({
        openPanelOnActionClick: true
    });

    chrome.contextMenus.create({
        id: MENU_ID,
        title: 'Traduire en Darija',
        contexts: ['selection']
    });
});

chrome.contextMenus.onClicked.addListener((info, tab) => {
    if (info.menuItemId !== MENU_ID || !info.selectionText) return;

    // Ouvrir le panneau directement pendant le geste utilisateur.
    // Ne pas mettre await avant cette instruction.
    chrome.sidePanel.open({ tabId: tab.id });

    // Transmettre le texte sélectionné au panneau latéral.
    chrome.storage.session.set({
        pendingText: info.selectionText
    });
});
