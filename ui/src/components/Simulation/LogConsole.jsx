import React, { useEffect, useRef } from 'react';

/**
 * @component LogConsole
 * @description Scrolling terminal view for mission logs and system messages.
 */
const LogConsole = ({ logs }) => {
  const logsEndRef = useRef(null);

  useEffect(() => {
    if (logsEndRef.current) {
      logsEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [logs]);

  return (
    <div className="log-console">
      {logs.map((log, index) => (
        <div key={index} className={`log-entry ${log.type}`}>
          <span className="log-time">[{log.time.toFixed(1)}s]</span> {log.msg}
        </div>
      ))}
      <div ref={logsEndRef} />
    </div>
  );
};

export default LogConsole;
