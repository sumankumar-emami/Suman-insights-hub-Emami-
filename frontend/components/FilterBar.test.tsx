import {
  fireEvent,
  render,
  screen,
  cleanup,
  act,
} from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { FilterBar } from "./FilterBar";

afterEach(() => {
  cleanup();
  vi.useRealTimers();
});

describe("FilterBar", () => {
  it("reports the selected region", () => {
    const onChange = vi.fn();

    render(
      <FilterBar
        filters={{}}
        brands={[]}
        onChange={onChange}
        onClear={vi.fn()}
      />,
    );
    fireEvent.change(screen.getByLabelText("Region"), {
      target: { value: "West" },
    });

    expect(onChange).toHaveBeenCalledWith({ region: "West" });
  });

  it("keeps the explicit false return filter", () => {
    const onChange = vi.fn();

    render(
      <FilterBar
        filters={{}}
        brands={[]}
        onChange={onChange}
        onClear={vi.fn()}
      />,
    );
    fireEvent.change(screen.getByLabelText("Return"), {
      target: { value: "false" },
    });

    expect(onChange).toHaveBeenCalledWith({ is_return: false });
  });

  it("debounces date changes", async () => {
    const onChange = vi.fn();
    vi.useFakeTimers();

    render(
      <FilterBar
        filters={{}}
        brands={[]}
        onChange={onChange}
        onClear={vi.fn()}
      />,
    );
    fireEvent.change(screen.getByLabelText("Date from"), {
      target: { value: "2030-01-01" },
    });

    expect(onChange).not.toHaveBeenCalled();
    await act(async () => {
      await vi.advanceTimersByTimeAsync(350);
    });
    expect(onChange).toHaveBeenCalledWith({ date_from: "2030-01-01" });
  });
});
