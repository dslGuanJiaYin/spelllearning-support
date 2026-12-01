/* 默认入口按浏览器语言前往已有的本地化页面。每个语言的静态链接和默认页面正文可直接访问。 */

/**
 * 根据浏览器偏好匹配当前页面中的语言链接。区域和书写系统子标签共用对应的基础语言。
 * 默认入口静态加载此脚本，只有存在同站点不同路径的匹配链接时才替换当前历史记录。
 * 保留查询参数和页面锚点。没有匹配项或已在匹配路径时继续显示当前文档。
 * @returns {void}
 */
function forwardToPreferredLanguage() {
  const current = new URL(window.location.href);
  const languageLinks = new Map();
  for (const link of document.querySelectorAll("a[data-redirect-locale]")) {
    const language = link.dataset.redirectLocale.toLowerCase().split("-")[0];
    languageLinks.set(language, link);
  }
  const preferences = navigator.languages?.length ? navigator.languages : [navigator.language];

  for (const preference of preferences) {
    if (!preference) continue;

    const language = preference.toLowerCase().split("-")[0];
    const link = languageLinks.get(language);
    if (!link) continue;

    const destination = new URL(link.href);
    if (destination.origin !== current.origin || destination.pathname === current.pathname) return;

    destination.search = current.search;
    destination.hash = current.hash;
    window.location.replace(destination.href);
    return;
  }
}

forwardToPreferredLanguage();
