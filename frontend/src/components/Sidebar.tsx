import {
  BrainCircuit,
  BookOpen,
  History,
  Settings,
  Sparkles,
  Files,
  Plus,
  PanelLeftClose,
} from "lucide-react";

interface Props {
  collapsed: boolean;
  active: string;
  onToggle: () => void;
  onSelect: (item: string) => void;
  onNew: () => void;
}

const navigation = [
  { label: "General AI", icon: Sparkles },
  { label: "Document Chat", icon: BookOpen },
  { label: "Hybrid AI", icon: BrainCircuit },
];

const secondary = [
  { label: "My Documents", icon: Files },
  { label: "Chat History", icon: History },
  { label: "Study Tools", icon: BookOpen },
  { label: "Settings", icon: Settings },
];

export function Sidebar({ collapsed, active, onToggle, onSelect, onNew }: Props) {
  return (
    <aside className={`sidebar ${collapsed ? "collapsed" : ""}`}>
      <div className="brand-row">
        <div className="brand-mark"><BrainCircuit size={19} /></div>
        {!collapsed && <div className="brand-name">NexaMind</div>}
        <button className="icon-button collapse-button" onClick={onToggle} aria-label="Toggle sidebar">
          <PanelLeftClose size={18} />
        </button>
      </div>

      <button className="new-chat" onClick={onNew}>
        <Plus size={17} />
        {!collapsed && <span>New conversation</span>}
      </button>

      <nav>
        {!collapsed && <div className="nav-label">Workspace</div>}
        {navigation.map(({ label, icon: Icon }) => (
          <button
            key={label}
            className={`nav-item ${active === label ? "active" : ""}`}
            onClick={() => onSelect(label)}
            title={collapsed ? label : undefined}
          >
            <Icon size={18} />
            {!collapsed && <span>{label}</span>}
          </button>
        ))}
        {!collapsed && <div className="nav-label">Library</div>}
        {secondary.map(({ label, icon: Icon }) => (
          <button
            key={label}
            className={`nav-item ${active === label ? "active" : ""}`}
            onClick={() => onSelect(label)}
            title={collapsed ? label : undefined}
          >
            <Icon size={18} />
            {!collapsed && <span>{label}</span>}
          </button>
        ))}
      </nav>

      <div className="profile-card">
        <div className="avatar">N</div>
        {!collapsed && (
          <div>
            <div className="profile-name">NexaMind Workspace</div>
            <div className="profile-status"><span /> Gemini connected</div>
          </div>
        )}
      </div>
    </aside>
  );
}
