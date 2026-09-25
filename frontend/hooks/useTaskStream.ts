"use client";

import { useEffect, useState, useCallback, useRef } from "react";
import { Task, TaskEvent, TaskStatus } from "@/types";

interface UseTaskStreamReturn {
  task: Task | null;
  events: TaskEvent[];
  isStreaming: boolean;
  error: string | null;
  refetch: () => Promise<void>;
}

export function useTaskStream(taskId: string | null): UseTaskStreamReturn {
  const [task, setTask] = useState<Task | null>(null);
  const [events, setEvents] = useState<TaskEvent[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const eventSourceRef = useRef<EventSource | null>(null);

  const fetchTask = useCallback(async () => {
    if (!taskId) return;
    try {
      const res = await fetch(`/api/tasks/${taskId}`);
      if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);
      const data: Task = await res.json();
      setTask(data);
      if (data.events) {
        setEvents(data.events);
      }
    } catch (err: any) {
      setError(err.message || "Failed to load task details");
    }
  }, [taskId]);

  useEffect(() => {
    if (!taskId) {
      setTask(null);
      setEvents([]);
      return;
    }

    // Initial fetch
    fetchTask();

    // Setup SSE connection
    const sseUrl = `/api/tasks/${taskId}/stream`;
    const es = new EventSource(sseUrl);
    eventSourceRef.current = es;
    setIsStreaming(true);

    es.addEventListener("task_event", (e: MessageEvent) => {
      try {
        const evData = JSON.parse(e.data);
        setEvents((prev) => {
          // Avoid duplicate event IDs
          if (prev.some((item) => item.id === evData.id)) return prev;
          return [...prev, evData];
        });

        // Update task state incrementally
        setTask((prev) => {
          if (!prev) return prev;
          return {
            ...prev,
            status: evData.task_status as TaskStatus,
            current_step: evData.current_step,
            steps_total: evData.steps_total,
          };
        });
      } catch (parseErr) {
        console.error("SSE parse error", parseErr);
      }
    });

    es.addEventListener("task_finished", (e: MessageEvent) => {
      setIsStreaming(false);
      es.close();
      // Re-fetch complete task state with final response, verification result, sources
      fetchTask();
    });

    es.onerror = () => {
      setIsStreaming(false);
      es.close();
    };

    return () => {
      es.close();
      eventSourceRef.current = null;
    };
  }, [taskId, fetchTask]);

  return { task, events, isStreaming, error, refetch: fetchTask };
}
