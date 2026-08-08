import Sidebar from './Sidebar';

const Layout = ({ currentView, setCurrentView, children }) => {
  return (
    <div className="flex h-screen w-full bg-bg-primary text-text-primary font-ui antialiased overflow-hidden">
      <Sidebar currentView={currentView} setCurrentView={setCurrentView} />
      <main className="flex-1 h-full overflow-y-auto relative p-8">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top_right,_var(--tw-gradient-stops))] from-bg-elevated/20 via-bg-primary to-bg-primary -z-10 pointer-events-none"></div>
        {children}
      </main>
    </div>
  );
};

export default Layout;
