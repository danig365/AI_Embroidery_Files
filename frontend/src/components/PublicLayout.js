import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { Scissors } from "lucide-react";
import "./LandingPage.css";

export function PublicNavbar() {
  const { t } = useTranslation();
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <nav className={`lp-navbar ${scrolled ? "scrolled" : ""}`}>
      <Link to="/" className="lp-nav-brand">
        <div className="lp-nav-logo">
          <Scissors size={20} />
        </div>
        <div className="lp-nav-title">
          <span>AI Embroidery</span>
        </div>
      </Link>
      <div className="lp-nav-actions">
        <Link to="/about" className="lp-nav-link">
          {t("landing.footerAbout")}
        </Link>
        <Link to="/blog" className="lp-nav-link">
          {t("blog.navTitle")}
        </Link>
        <Link to="/signin" className="lp-nav-link">
          {t("landing.login")}
        </Link>
        <Link to="/signin" className="lp-nav-btn lp-nav-btn-outline lp-nav-btn-mobile-only">
          {t("landing.login")}
        </Link>
        <Link to="/signup" className="lp-nav-btn lp-nav-btn-primary">
          {t("landing.getStarted")}
        </Link>
      </div>
    </nav>
  );
}

export function PublicFooter() {
  const { t } = useTranslation();

  return (
    <footer className="lp-footer">
      <div className="lp-footer-inner">
        <div className="lp-footer-brand">
          <div className="lp-nav-brand" style={{ textDecoration: "none" }}>
            <div className="lp-nav-logo" style={{ width: 28, height: 28 }}>
              <Scissors size={14} />
            </div>
            <span style={{ fontSize: 14, fontWeight: 700, color: "#9ca3af" }}>
              AI Embroidery
            </span>
          </div>
        </div>
        <div className="lp-footer-links">
          <Link to="/" className="lp-footer-link">{t("landing.footerHome")}</Link>
          <Link to="/about" className="lp-footer-link">{t("landing.footerAbout")}</Link>
          <Link to="/blog" className="lp-footer-link">{t("blog.navTitle")}</Link>
          <Link to="/privacy" className="lp-footer-link">{t("landing.footerPrivacy")}</Link>
        </div>
        <p className="lp-footer-copy">
          &copy; {new Date().getFullYear()} AI Embroidery Files. {t("landing.footerRights")}
        </p>
      </div>
    </footer>
  );
}
