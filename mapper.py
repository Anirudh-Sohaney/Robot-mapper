import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.widgets import Button, TextBox, Slider
import numpy as np

def map(initial_position, map_size):
    plt.style.use('dark_background')
    fig = plt.figure(figsize=(14, 9))
    fig.patch.set_facecolor('black')
    
    ax = plt.axes([0.05, 0.25, 0.7, 0.7])
    ax.set_facecolor('black')
    
    width, height = map_size
    
    ax.set_xlim(-1, width + 1)
    ax.set_ylim(-1, height + 1)
    ax.set_xlabel('X (width)', color='white')
    ax.set_ylabel('Y (height)', color='white')
    ax.set_title('Robot Path Mapper', color='white', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3, color='gray')
    ax.set_aspect('equal')
    ax.tick_params(colors='white')
    
    coordinates = [initial_position]
    key_points = [initial_position]
    
    path_line, = ax.plot([], [], 'b-', alpha=0.3, linewidth=1)
    waypoints, = ax.plot([], [], 'co', markersize=3, alpha=0.5)
    key_points_plot, = ax.plot([], [], 'yo', markersize=8, alpha=0.8)
    start_point, = ax.plot([initial_position[0]], [initial_position[1]], 'go', markersize=12)
    end_point, = ax.plot([], [], 'rs', markersize=12)
    robot, = ax.plot([], [], 'bo', markersize=15)
    trail, = ax.plot([], [], 'b-', linewidth=2, alpha=0.7)
    
    annot = ax.annotate("", xy=(0,0), xytext=(10,10), textcoords="offset points",
                       bbox=dict(boxstyle="round", fc="yellow", alpha=0.8),
                       arrowprops=dict(arrowstyle="->", color='yellow'),
                       color='black', fontweight='bold')
    annot.set_visible(False)
    
    trail_x = []
    trail_y = []
    anim_obj = [None]
    
    ax_x = plt.axes([0.82, 0.80, 0.12, 0.04])
    ax_y = plt.axes([0.82, 0.75, 0.12, 0.04])
    text_x = TextBox(ax_x, 'X:', initial="50", color='white', hovercolor='lightgray', textalignment='left')
    text_y = TextBox(ax_y, 'Y:', initial="50", color='white', hovercolor='lightgray', textalignment='left')
    text_x.text_disp.set_color('black')
    text_y.text_disp.set_color('black')
    
    ax_curve = plt.axes([0.82, 0.65, 0.12, 0.03])
    ax_steps = plt.axes([0.82, 0.58, 0.12, 0.03])
    slider_curve = Slider(ax_curve, 'Curve', -5, 5, valinit=0, valstep=0.5, color='cyan')
    slider_steps = Slider(ax_steps, 'Steps', 1, 20, valinit=1, valstep=1, color='cyan')
    
    ax_add = plt.axes([0.82, 0.48, 0.12, 0.05])
    ax_undo = plt.axes([0.82, 0.42, 0.12, 0.05])
    ax_print = plt.axes([0.82, 0.36, 0.12, 0.05])
    ax_play = plt.axes([0.82, 0.30, 0.12, 0.05])
    ax_clear = plt.axes([0.82, 0.24, 0.12, 0.05])
    
    btn_add = Button(ax_add, 'Add Point', color='green', hovercolor='lightgreen')
    btn_undo = Button(ax_undo, 'Undo', color='orange', hovercolor='yellow')
    btn_print = Button(ax_print, 'Print Points', color='blue', hovercolor='lightblue')
    btn_play = Button(ax_play, 'Play Animation', color='purple', hovercolor='violet')
    btn_clear = Button(ax_clear, 'Clear All', color='red', hovercolor='salmon')
    
    status_text = ax.text(0.02, 0.98, '', transform=fig.transFigure, 
                         color='yellow', fontsize=10, verticalalignment='top')
    
    def update_plot():
        if len(coordinates) > 0:
            xs = [c[0] for c in coordinates]
            ys = [c[1] for c in coordinates]
            path_line.set_data(xs, ys)
            waypoints.set_data(xs, ys)
            
            key_xs = [c[0] for c in key_points]
            key_ys = [c[1] for c in key_points]
            key_points_plot.set_data(key_xs, key_ys)
            
            if len(coordinates) > 1:
                end_point.set_data([xs[-1]], [ys[-1]])
            else:
                end_point.set_data([], [])
            
            status_text.set_text(f'Total Points: {len(coordinates)} | Key Points: {len(key_points)}')
        fig.canvas.draw_idle()
    
    def generate_curve(start, target, curve, steps):
        points = []
        t = np.linspace(0, 1, steps + 1)
        
        dx = target[0] - start[0]
        dy = target[1] - start[1]
        
        perp_x = -dy
        perp_y = dx
        
        length = np.sqrt(perp_x**2 + perp_y**2)
        if length > 0:
            perp_x = perp_x / length * curve * 10
            perp_y = perp_y / length * curve * 10
        
        ctrl_x = (start[0] + target[0]) / 2 + perp_x
        ctrl_y = (start[1] + target[1]) / 2 + perp_y
        
        for i in range(1, len(t)):
            ti = t[i]
            x = (1-ti)**2 * start[0] + 2*(1-ti)*ti * ctrl_x + ti**2 * target[0]
            y = (1-ti)**2 * start[1] + 2*(1-ti)*ti * ctrl_y + ti**2 * target[1]
            points.append((x, y))
        
        return points
    
    def on_add(event):
        try:
            x = float(text_x.text)
            y = float(text_y.text)
            curve = slider_curve.val
            steps = int(slider_steps.val)
            
            if x < 0 or x > width or y < 0 or y > height:
                status_text.set_text(f'Error: Point ({x}, {y}) is outside map bounds!')
                status_text.set_color('red')
                fig.canvas.draw_idle()
                return
            
            start = coordinates[-1]
            target = (x, y)
            
            if steps == 1 and curve == 0:
                coordinates.append(target)
            else:
                curve_points = generate_curve(start, target, curve, steps)
                coordinates.extend(curve_points)
            
            key_points.append(target)
            update_plot()
            status_text.set_color('yellow')
        except ValueError:
            status_text.set_text('Error: Invalid X or Y value!')
            status_text.set_color('red')
            fig.canvas.draw_idle()
    
    def on_undo(event):
        if len(key_points) > 1:
            last_key = key_points.pop()
            
            while len(coordinates) > 0 and coordinates[-1] != key_points[-1]:
                coordinates.pop()
            
            update_plot()
        else:
            status_text.set_text('Cannot undo: Only starting point remains!')
            status_text.set_color('red')
            fig.canvas.draw_idle()
    
    def on_print(event):
        print("\n" + "="*60)
        print(f"{'ROBOT PATH WAYPOINTS':^60}")
        print("="*60)
        print(f"Map Size: {width} x {height}")
        print(f"Total Waypoints: {len(coordinates)}")
        print(f"Key Points: {len(key_points)}")
        print("-"*60)
        
        for i, (x, y) in enumerate(coordinates):
            is_key = (x, y) in key_points
            marker = "★" if is_key else "•"
            print(f"{marker} Point {i:3d}: ({x:7.2f}, {y:7.2f})" + (" [KEY]" if is_key else ""))
        
        print("="*60 + "\n")
        
        status_text.set_text('Points printed to console!')
        status_text.set_color('green')
        fig.canvas.draw_idle()
    
    def on_clear(event):
        coordinates.clear()
        key_points.clear()
        coordinates.append(initial_position)
        key_points.append(initial_position)
        update_plot()
        status_text.set_text('All points cleared!')
        status_text.set_color('yellow')
    
    def reset_animation():
        trail_x.clear()
        trail_y.clear()
        robot.set_data([], [])
        trail.set_data([], [])
        fig.canvas.draw_idle()
    
    def init_anim():
        robot.set_data([], [])
        trail.set_data([], [])
        return robot, trail
    
    def animate(frame):
        if frame < len(coordinates):
            x, y = coordinates[frame]
            robot.set_data([x], [y])
            
            trail_x.append(x)
            trail_y.append(y)
            trail.set_data(trail_x, trail_y)
        
        return robot, trail
    
    def on_play(event):
        if len(coordinates) < 2:
            status_text.set_text('Add at least one point to animate!')
            status_text.set_color('red')
            fig.canvas.draw_idle()
            return
        
        reset_animation()
        try:
            if anim_obj[0] is not None:
                anim_obj[0].event_source.stop()
        except:
            pass
        
        anim_obj[0] = animation.FuncAnimation(
            fig, animate, init_func=init_anim,
            frames=len(coordinates) + 1,
            interval=100, blit=True, repeat=False
        )
        status_text.set_text('Animation playing...')
        status_text.set_color('green')
    
    def on_hover(event):
        if event.inaxes == ax:
            if event.xdata is not None and event.ydata is not None:
                distances = [(np.sqrt((x - event.xdata)**2 + (y - event.ydata)**2), i) 
                            for i, (x, y) in enumerate(coordinates)]
                
                if distances:
                    min_dist, idx = min(distances)
                    
                    if min_dist < 5:
                        x, y = coordinates[idx]
                        annot.xy = (x, y)
                        annot.set_text(f"({x:.2f}, {y:.2f})")
                        annot.set_visible(True)
                        fig.canvas.draw_idle()
                    else:
                        annot.set_visible(False)
                        fig.canvas.draw_idle()
    
    btn_add.on_clicked(on_add)
    btn_undo.on_clicked(on_undo)
    btn_print.on_clicked(on_print)
    btn_play.on_clicked(on_play)
    btn_clear.on_clicked(on_clear)
    fig.canvas.mpl_connect("motion_notify_event", on_hover)
    
    update_plot()
    
    plt.show()

