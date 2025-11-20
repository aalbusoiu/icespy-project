///
/// Copyright © 2023 ThingsBoard, Inc.
///

import { Component, Input, OnInit, ViewEncapsulation } from '@angular/core';

@Component({
  selector: 'future-traffic-light-view',
  templateUrl: './future-traffic-light-view.component.html',
  styleUrls: [
    './future-traffic-light-view.component.scss'
  ],
  encapsulation: ViewEncapsulation.None
})
export class FutureExtendedTrafficLightViewComponent implements OnInit {
  @Input() trafficLights: number = 7;
  trafficLightData: { value: number, thresholdGreenYellow: number, thresholdYellowRed: number}[] = [];


  constructor() {}

  ngOnInit(): void {
    this.trafficLightData = Array.from({ length: this.trafficLights }, (_, index) => ({
      value: Math.floor(Math.random() * 100),
      thresholdGreenYellow: 34,
      thresholdYellowRed: 67,
    }));
  }
}
