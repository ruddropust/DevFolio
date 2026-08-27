import { useEffect, useRef, useState } from "react";
import { Link, NavLink, Outlet } from "react-router-dom";
import { BookOpen, Blocks, Check, Github, Linkedin, Menu, Moon, Sparkles, SquareTerminal, Sun, X } from "lucide-react";
import { useTheme } from "../../context/ThemeContext";
import { useAuth } from "../../context/AuthContext";
import { useQuery } from "@tanstack/react-query";
import api from "../../api/axios";

const links = [
  ["/", "Home"], ["/about", "About"], ["/projects", "Projects"],
  ["/blog", "Blog"], ["/contact", "Contact"],
];

const skinOptions = [
  { value: "A", label: "Editorial", Icon: BookOpen },
  { value: "B", label: "Terminal", Icon: SquareTerminal },
  { value: "C", label: "Brutalist", Icon: Blocks },
  { value: "D", label: "Gradient", Icon: Sparkles },
];

export default function Layout() {
  const [open, setOpen] = useState(false);
  const [skinMenuOpen, setSkinMenuOpen] = useState(false);
  const skinPickerRef = useRef(null);
  const { theme, skin, setSkin, toggleTheme } = useTheme();
  const { isOwner, logout } = useAuth();
  const profile = useQuery({ queryKey: ["profile"], queryFn: async () => (await api.get("/profile/")).data });
  const brandName = profile.data?.full_name || "DevFolio";
  const activeSkin = skinOptions.find((option) => option.value === skin) || skinOptions[3];
  const ActiveSkinIcon = activeSkin.Icon;

  useEffect(() => {
    if (!skinMenuOpen) return undefined;
    const closeOnOutsideClick = (event) => {
      if (!skinPickerRef.current?.contains(event.target)) setSkinMenuOpen(false);
    };
    document.addEventListener("pointerdown", closeOnOutsideClick);
    return () => document.removeEventListener("pointerdown", closeOnOutsideClick);
  }, [skinMenuOpen]);

  return <>
    <a className="skip-link" href="#main">Skip to content</a>
    <header className="site-header">
      <div className="container nav">
        <Link className="brand" to="/" onClick={() => setOpen(false)}><span className="brand-mark">{brandName.slice(0, 1)}</span><span>{brandName}</span></Link>
        <nav className="nav-links" aria-label="Primary">{links.map(([to, label]) => <NavLink key={to} to={to} end={to === "/"}>{label}</NavLink>)}{isOwner && <NavLink to="/dashboard">Dashboard</NavLink>}</nav>
        <div className="nav-actions">
          <div className="skin-picker" ref={skinPickerRef}>
            <button className="skin-trigger" type="button" onClick={() => setSkinMenuOpen((value) => !value)} aria-haspopup="menu" aria-expanded={skinMenuOpen} aria-controls="skin-menu" aria-label={`Choose visual theme. Current: ${activeSkin.label}`} title={`Theme: ${activeSkin.label}`}><ActiveSkinIcon size={18} aria-hidden="true" /></button>
            {skinMenuOpen && <div className="skin-menu" id="skin-menu" role="menu" aria-label="Visual themes">{skinOptions.map(({ value, label, Icon }) => <button key={value} className={`skin-option${skin === value ? " active" : ""}`} type="button" role="menuitemradio" aria-checked={skin === value} onClick={() => { setSkin(value); setSkinMenuOpen(false); }}><Icon size={17} aria-hidden="true" /><span>{label}</span>{skin === value && <Check className="skin-option-check" size={15} aria-hidden="true" />}</button>)}</div>}
          </div>
          <button className="icon-button" type="button" onClick={toggleTheme} aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}>{theme === "dark" ? <Sun size={18} /> : <Moon size={18} />}</button>
          {isOwner && <button className="button button-secondary small" type="button" onClick={logout}>Log out</button>}
          <button className="menu-button" type="button" onClick={() => setOpen((value) => !value)} aria-label="Toggle navigation">{open ? <X size={20} /> : <Menu size={20} />}</button>
        </div>
      </div>
      <div className={`container mobile-nav ${open ? "open" : ""}`}>{links.map(([to, label]) => <NavLink key={to} to={to} end={to === "/"} onClick={() => setOpen(false)}>{label}</NavLink>)}{isOwner && <NavLink to="/dashboard" onClick={() => setOpen(false)}>Dashboard</NavLink>}</div>
    </header>
    <main id="main"><Outlet /></main>
    <footer className="site-footer"><div className="container footer-row"><div><div className="brand"><span className="brand-mark">{brandName.slice(0, 1)}</span><span>{brandName}</span></div><p className="small" style={{ marginTop: 8 }}>Building useful things with care.</p></div><div className="footer-links"><Link to="/about">About</Link><Link to="/projects">Projects</Link><Link to="/blog">Blog</Link><Link to="/contact">Contact</Link></div><div className="social-row">{profile.data?.github_url && <a className="social-link" href={profile.data.github_url} target="_blank" rel="noreferrer" aria-label="GitHub"><Github size={18} /></a>}{profile.data?.linkedin_url && <a className="social-link" href={profile.data.linkedin_url} target="_blank" rel="noreferrer" aria-label="LinkedIn"><Linkedin size={18} /></a>}</div></div><div className="container small muted" style={{ marginTop: 24 }}>© {new Date().getFullYear()} {brandName}. All rights reserved.</div></footer>
  </>;
}
